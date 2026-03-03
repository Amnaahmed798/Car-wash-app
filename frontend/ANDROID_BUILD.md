# Android App Build Guide

## Sandpiper Car Wash - Android Application

This guide covers building and deploying the Sandpiper Car Wash Android app using Capacitor.

## Prerequisites

### Required Software

1. **Node.js** (v18 or higher)
   ```bash
   node --version  # Should be v18+
   ```

2. **Android Studio** (Arctic Fox or newer)
   - Download from: https://developer.android.com/studio
   - Install Android SDK
   - Install Android SDK Platform (API 33 or higher)
   - Install Android SDK Build-Tools

3. **Java JDK** (v17 or higher)
   ```bash
   java --version  # Should be 17+
   ```

4. **Capacitor CLI**
   ```bash
   npm install -g @capacitor/cli
   ```

## Initial Setup

### 1. Install Dependencies

```bash
cd frontend
npm install
```

### 2. Initialize Capacitor (First Time Only)

```bash
npm run cap:init
# When prompted:
# - App name: Sandpiper Car Wash
# - App ID: com.sandpiper.carwash
```

### 3. Add Android Platform

```bash
npm run cap:add:android
```

This creates the `android/` directory with the native Android project.

### 4. Sync Web Assets

```bash
npm run build:android
# This runs: next build && cap sync
```

## Building the App

### Development Build (Debug)

1. **Open Android Studio**
   ```bash
   npm run cap:open:android
   ```

2. **Wait for Gradle Sync** to complete

3. **Click Run** (green play button) or press `Shift+F10`

4. **Select Device**:
   - Physical device (USB debugging enabled)
   - OR Android Emulator

### Production Build (Release APK)

#### Option 1: Using Android Studio

1. Open Android Studio:
   ```bash
   npm run cap:open:android
   ```

2. Go to **Build** → **Generate Signed Bundle / APK**

3. Select **APK** → **Next**

4. **Create New Keystore** (first time only):
   - Key store path: `~/.android/keystores/sandpiper-release.keystore`
   - Password: [choose a strong password]
   - Alias: `sandpiper`
   - Validity: 25 years
   - Fill in certificate details

5. Select **release** build variant

6. Check **V1 (Jar Signature)** and **V2 (Full APK Signature)**

7. Click **Finish**

#### Option 2: Using Command Line

```bash
cd android

# Create keystore (first time only)
keytool -genkey -v -keystore ~/.android/keystores/sandpiper-release.keystore \
  -alias sandpiper -keyalg RSA -keysize 2048 -validity 10000

# Build release APK
./gradlew assembleRelease

# APK location: android/app/build/outputs/apk/release/app-release-unsigned.apk
```

### Building AAB (for Play Store)

```bash
cd android
./gradlew bundleRelease

# AAB location: android/app/build/outputs/bundle/release/app-release.aab
```

## Configuration

### Update App Info

Edit `capacitor.config.json`:

```json
{
  "appId": "com.sandpiper.carwash",
  "appName": "Sandpiper Car Wash"
}
```

### Update App Version

Edit `android/app/build.gradle`:

```gradle
android {
  defaultConfig {
    versionCode 1
    versionName "1.0.0"
  }
}
```

### App Icons

Replace icons in `frontend/public/icons/`:
- `icon-72x72.png`
- `icon-96x96.png`
- `icon-128x128.png`
- `icon-144x144.png`
- `icon-152x152.png`
- `icon-192x192.png`
- `icon-384x384.png`
- `icon-512x512.png`

Then sync:
```bash
npm run cap:sync
```

### Splash Screen

Replace `frontend/public/splash.png` (1024x1024px recommended)

Then sync:
```bash
npm run cap:sync
```

## Native Features

The app includes these native features via Capacitor:

| Feature | Plugin | Usage |
|---------|--------|-------|
| **GPS Location** | `@capacitor/geolocation` | Washer tracking |
| **Camera** | `@capacitor/camera` | Profile pictures, booking photos |
| **Push Notifications** | `@capacitor/push-notifications` | Booking updates |
| **Status Bar** | `@capacitor/status-bar` | Native status bar styling |
| **Splash Screen** | `@capacitor/splash-screen` | App launch screen |
| **Keyboard** | `@capacitor/keyboard` | Better keyboard handling |
| **Haptics** | `@capacitor/haptics` | Touch feedback |
| **Network** | `@capacitor/network` | Offline detection |
| **Share** | `@capacitor/share` | Share bookings |

## Testing

### On Physical Device

1. Enable **Developer Options** on Android device
2. Enable **USB Debugging**
3. Connect via USB
4. Run from Android Studio

### On Emulator

1. Open **Device Manager** in Android Studio
2. Create new virtual device
3. Select phone with Play Store (for push notifications)
4. Run from Android Studio

### Testing Production Build

```bash
cd android
./gradlew installDebug
```

## Play Store Deployment

### 1. Create Google Play Console Account

- Visit: https://play.google.com/console
- Pay one-time $25 fee
- Complete developer profile

### 2. Prepare Store Listing

**Required Assets**:
- App icon (512x512px PNG)
- Feature graphic (1024x500px PNG)
- Screenshots (at least 2, 1080x1920px)
- Short description (80 chars)
- Full description (4000 chars)

### 3. Upload AAB

1. Go to **Production** → **Create new release**
2. Upload `app-release.aab`
3. Fill in release notes
4. Save and review

### 4. Content Rating

1. Complete content rating questionnaire
2. Submit for rating (usually E for Everyone)

### 5. Pricing & Distribution

1. Set price (free or paid)
2. Select countries
3. Accept terms

### 6. Submit for Review

1. Review all sections (must all be green)
2. Submit for review
3. Wait 1-7 days for approval

## Troubleshooting

### Build Errors

**Error: SDK not found**
```bash
export ANDROID_HOME=$HOME/Android/Sdk
export PATH=$PATH:$ANDROID_HOME/tools:$ANDROID_HOME/platform-tools
```

**Error: Java version mismatch**
```bash
# Edit android/app/build.gradle
compileOptions {
    sourceCompatibility JavaVersion.VERSION_17
    targetCompatibility JavaVersion.VERSION_17
}
```

### App Crashes

**Check Logcat**:
```bash
adb logcat | grep -i sandpiper
```

**Clear build cache**:
```bash
cd android
./gradlew clean
cd ..
npm run cap:sync
```

### Push Notifications Not Working

1. Ensure app is signed with release keystore
2. Check Firebase/FCM configuration
3. Verify notification permissions granted

## Performance Optimization

### Enable ProGuard (Code Shrinking)

Edit `android/app/build.gradle`:

```gradle
buildTypes {
    release {
        minifyEnabled true
        shrinkResources true
        proguardFiles getDefaultProguardFile('proguard-android-optimize.txt'), 'proguard-rules.pro'
    }
}
```

### Optimize Images

```bash
# Compress images before build
npx imagemin public/icons/* --out-dir=public/icons-optimized
```

### Enable Web View Optimization

The app uses Next.js static export for faster load times.

## Updates & Maintenance

### Updating App

1. Make changes to web code
2. Build and sync:
   ```bash
   npm run build:android
   ```
3. Test in Android Studio
4. Increment version in `build.gradle`
5. Build new release
6. Deploy to Play Store

### Updating Capacitor

```bash
npm install @capacitor/core@latest @capacitor/cli@latest
npm run cap:sync
```

### Updating Android Platform

```bash
rm -rf android
npm run cap:add:android
npm run cap:sync
```

## Support

For issues:
- Capacitor Docs: https://capacitorjs.com/docs
- Android Studio: https://developer.android.com/studio/intro
- Play Console: https://support.google.com/googleplay/android-developer

## License

Copyright © 2024 Sandpiper Car Wash. All rights reserved.
