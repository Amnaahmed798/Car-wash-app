from fastapi import APIRouter, HTTPException, Query
from typing import List, Dict, Any
import httpx
import logging

router = APIRouter(prefix="/geocoding", tags=["geocoding"])

# Configure logging
logger = logging.getLogger(__name__)

@router.get("/search")
async def search_locations(
    q: str = Query(..., description="Search query for location"),
    limit: int = Query(5, ge=1, le=20, description="Number of results to return"),
    countrycodes: str = Query("SA", description="Country codes to limit search (comma separated)")
):
    """
    Search for locations using Nominatim API via server-side proxy to avoid CORS issues
    """
    try:
        # Validate input
        if not q or len(q.strip()) < 2:
            raise HTTPException(status_code=400, detail="Query must be at least 2 characters long")

        # Build the Nominatim API URL
        base_url = "https://nominatim.openstreetmap.org/search"
        params = {
            "format": "json",
            "q": q,
            "countrycodes": countrycodes,
            "bounded": "1",
            "viewbox": "34.485,16.279,55.666,32.154",  # Saudi Arabia bounding box
            "limit": limit
        }

        # Make request to Nominatim API
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(base_url, params=params)

            if response.status_code != 200:
                logger.error(f"Nominatim API error: {response.status_code}")
                raise HTTPException(status_code=500, detail="Geocoding service temporarily unavailable")

            data = response.json()

            # Filter results to ensure they are in Saudi Arabia
            sa_results = []
            for result in data:
                display_name = result.get('display_name', '').lower()
                address = result.get('address', {})

                # Check if result is in Saudi Arabia
                if (any(keyword in display_name for keyword in ['saudi', 'السعودية', 'saudi arabia']) or
                    result.get('country_code', '').lower() == 'sa' or
                    address.get('country_code', '').lower() == 'sa' or
                    (address.get('country') and any(keyword in address['country'].lower() for keyword in ['saudi', 'السعودية']))):

                    sa_results.append({
                        'id': result.get('place_id'),
                        'lat': float(result.get('lat', 0)),
                        'lon': float(result.get('lon', 0)),
                        'display_name': result.get('display_name'),
                        'address': result.get('address'),
                        'type': result.get('type'),
                        'importance': result.get('importance')
                    })

            return {
                "results": sa_results,
                "total_found": len(data),
                "total_filtered": len(sa_results)
            }

    except httpx.TimeoutException:
        logger.error("Timeout occurred during geocoding request")
        # Return empty results instead of throwing an error to allow graceful degradation
        return {
            "results": [],
            "total_found": 0,
            "total_filtered": 0,
            "warning": "Geocoding service is temporarily unavailable. Please try again later."
        }
    except httpx.RequestError as e:
        logger.error(f"Request error during geocoding: {str(e)}")
        # Return empty results instead of throwing an error to allow graceful degradation
        return {
            "results": [],
            "total_found": 0,
            "total_filtered": 0,
            "warning": "Geocoding service is temporarily unavailable. Please try again later."
        }
    except ValueError as e:
        logger.error(f"JSON decode error during geocoding: {str(e)}")
        # Return empty results instead of throwing an error to allow graceful degradation
        return {
            "results": [],
            "total_found": 0,
            "total_filtered": 0,
            "warning": "Geocoding service returned invalid data."
        }
    except Exception as e:
        logger.error(f"Unexpected error during geocoding: {str(e)}")
        # Return empty results instead of throwing an error to allow graceful degradation
        return {
            "results": [],
            "total_found": 0,
            "total_filtered": 0,
            "warning": "An unexpected error occurred during geocoding."
        }


@router.get("/reverse")
async def reverse_geocode(
    lat: float = Query(..., ge=-90, le=90, description="Latitude"),
    lon: float = Query(..., ge=-180, le=180, description="Longitude")
):
    """
    Reverse geocode coordinates to get address information
    """
    try:
        # Build the reverse geocoding URL
        base_url = "https://nominatim.openstreetmap.org/reverse"
        params = {
            "format": "json",
            "lat": str(lat),
            "lon": str(lon),
            "addressdetails": "1"
        }

        # Make request to Nominatim API
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.get(base_url, params=params)

            if response.status_code != 200:
                logger.error(f"Nominatim reverse geocoding error: {response.status_code}")
                raise HTTPException(status_code=500, detail="Reverse geocoding service temporarily unavailable")

            data = response.json()

            # Verify the result is in Saudi Arabia
            address = data.get('address', {})
            display_name = data.get('display_name', '').lower()

            if not (any(keyword in display_name for keyword in ['saudi', 'السعودية', 'saudi arabia']) or
                   data.get('country_code', '').lower() == 'sa' or
                   address.get('country_code', '').lower() == 'sa' or
                   (address.get('country') and any(keyword in address['country'].lower() for keyword in ['saudi', 'السعودية']))):

                raise HTTPException(status_code=400, detail="Location is outside Saudi Arabia")

            return {
                "address": data.get('address'),
                "display_name": data.get('display_name'),
                "lat": float(data.get('lat', lat)),
                "lon": float(data.get('lon', lon)),
                "type": data.get('type'),
                "class": data.get('class')
            }

    except httpx.TimeoutException:
        logger.error("Timeout occurred during reverse geocoding request")
        raise HTTPException(status_code=500, detail="Reverse geocoding service is temporarily unavailable")
    except httpx.RequestError as e:
        logger.error(f"Request error during reverse geocoding: {str(e)}")
        raise HTTPException(status_code=500, detail="Network error occurred during reverse geocoding")
    except ValueError as e:
        logger.error(f"JSON decode error during reverse geocoding: {str(e)}")
        raise HTTPException(status_code=500, detail="Invalid response from reverse geocoding service")
    except Exception as e:
        logger.error(f"Unexpected error during reverse geocoding: {str(e)}")
        raise HTTPException(status_code=500, detail="An unexpected error occurred during reverse geocoding")