#!/bin/bash

# Sandpiper Car Wash - Android App Quick Start Script
# This script sets up the Android app from scratch

set -e  # Exit on error

echo "🚗 Sandpiper Car Wash - Android App Setup"
echo "=========================================="
echo ""

# Check prerequisites
echo "📋 Checking prerequisites..."

# Check Node.js
if ! command -v node &> /dev/null; then
    echo "❌ Node.js not found. Please install Node.js v18 or higher."
    exit 1
fi
NODE_VERSION=$(node --version | cut -d'v' -f2 | cut -d'.' -f1)
if [ "$NODE_VERSION" -lt 18 ]; then
    echo "❌ Node.js version must be 18 or higher. Current: $NODE_VERSION"
    exit 1
fi
echo "✅ Node.js $(node --version)"

# Check npm
if ! command -v npm &> /dev/null; then
    echo "❌ npm not found. Please install Node.js."
    exit 1
fi
echo "✅ npm $(npm --version)"

# Check Java
if ! command -v java &> /dev/null; then
    echo "❌ Java not found. Please install JDK 17 or higher."
    echo "   Download from: https://adoptium.net/"
    exit 1
fi
JAVA_VERSION=$(java --version | head -n1 | awk '{print $2}')
echo "✅ Java $JAVA_VERSION"

# Check Android Studio (optional for now)
ANDROID_STUDIO_INSTALLED=false
if command -v studio &> /dev/null || [ -d "/Applications/Android Studio.app" ] || [ -d "$HOME/android-studio" ]; then
    ANDROID_STUDIO_INSTALLED=true
    echo "✅ Android Studio detected"
else
    echo "⚠️  Android Studio not detected (will be needed for building)"
fi

echo ""
echo "📦 Installing dependencies..."
cd "$(dirname "$0")"

# Install npm dependencies
npm install

echo ""
echo "⚙️  Initializing Capacitor..."

# Initialize Capacitor if not already done
if [ ! -f "capacitor.config.json" ]; then
    npx cap init "Sandpiper Car Wash" "com.sandpiper.carwash" --web-dir=out
else
    echo "✅ Capacitor already initialized"
fi

echo ""
echo "🔨 Building Next.js app..."
npm run build

echo ""
echo "📱 Adding Android platform..."

# Add Android if not already done
if [ ! -d "android" ]; then
    npx cap add android
else
    echo "✅ Android platform already added"
fi

echo ""
echo "🔄 Syncing web assets..."
npx cap sync android

echo ""
echo "✅ Setup complete!"
echo ""
echo "📱 Next Steps:"
echo "   1. Install dependencies in Android project:"
echo "      cd android && ./gradlew build"
echo ""
echo "   2. Open in Android Studio:"
echo "      npm run cap:open:android"
echo ""
echo "   3. Run on device/emulator:"
echo "      Click the green Play button in Android Studio"
echo ""
echo "   4. Build production APK:"
echo "      See ANDROID_BUILD.md for detailed instructions"
echo ""
echo "📚 Documentation:"
echo "   - ANDROID_BUILD.md - Complete build guide"
echo "   - https://capacitorjs.com/docs - Capacitor docs"
echo ""
echo "🎉 Your Android app is ready!"
