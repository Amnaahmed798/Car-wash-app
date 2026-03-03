# Production Readiness Checklist - Android App

## ✅ Code & Architecture

- [x] **Capacitor v6** integrated with Next.js
- [x] **Native plugins** configured (GPS, Camera, Notifications, etc.)
- [x] **Mobile-optimized layout** with safe areas
- [x] **Offline detection** implemented
- [x] **Haptic feedback** for better UX
- [x] **Back button handling** for Android
- [x] **Keyboard handling** for forms
- [x] **Status bar styling** configured

## ✅ PWA & Manifest

- [x] **Web App Manifest** created
- [x] **App shortcuts** defined
- [x] **Icons** configured (all sizes)
- [x] **Screenshots** placeholders ready
- [x] **Share target** configured
- [x] **Theme color** set (#fbbf24)

## ✅ Build Configuration

- [x] **capacitor.config.json** configured
- [x] **package.json** scripts added
- [x] **Production build** script ready
- [x] **Keystore** path configured
- [x] **Android permissions** set

## 📋 Pre-Launch Tasks

### App Assets (TODO)

- [ ] **App Icon** (512x512px PNG)
  - Replace `frontend/public/icons/icon-512x512.png`
  - Should be square, no transparency
  - Follow Material Design guidelines

- [ ] **Feature Graphic** (1024x500px PNG)
  - Create for Play Store listing
  - Shows at top of store page

- [ ] **Screenshots** (1080x1920px minimum)
  - Home screen
  - Booking flow
  - Washer dashboard (if applicable)
  - Profile page
  - Save to `frontend/public/screenshots/`

- [ ] **Splash Screen** (1024x1024px recommended)
  - Replace `frontend/public/splash.png`
  - Centered logo on brand color background

### Backend Configuration (TODO)

- [ ] **Update Backend URL** for production
  ```bash
  # Edit .env.local
  NEXT_PUBLIC_BACKEND_URL=https://api.sandpiper.com
  ```

- [ ] **CORS Configuration** on backend
  ```python
  # backend/src/main.py
  allow_origins=[
      "http://localhost:3000",
      "https://sandpiper.com",
      "capacitor://localhost",  # For Capacitor
      "http://localhost",  # For local testing
  ]
  ```

- [ ] **Push Notifications Setup**
  - Create Firebase project
  - Add `google-services.json` to `android/app/`
  - Configure FCM in backend

### Security (TODO)

- [ ] **Generate Release Keystore**
  ```bash
  keytool -genkey -v -keystore ~/.android/keystores/sandpiper-release.keystore \
    -alias sandpiper -keyalg RSA -keysize 2048 -validity 10000
  ```

- [ ] **Store Keystore Passwords** securely
  - Use environment variables or secret manager
  - Never commit to git

- [ ] **Enable ProGuard** (code shrinking)
  - Edit `android/app/build.gradle`
  - Test thoroughly after enabling

- [ ] **API Token Security**
  - Ensure tokens are stored securely
  - Use encrypted storage for sensitive data

### Testing (TODO)

- [ ] **Test on Physical Devices**
  - Samsung Galaxy (Android 12+)
  - Google Pixel (Android 13+)
  - Test GPS accuracy for washers

- [ ] **Test Native Features**
  - [ ] GPS location tracking
  - [ ] Camera (profile pictures)
  - [ ] Push notifications
  - [ ] Offline mode
  - [ ] Back button navigation

- [ ] **Performance Testing**
  - App cold start time (< 3 seconds)
  - Memory usage (< 200MB typical)
  - Battery impact (minimal)

- [ ] **Network Testing**
  - WiFi
  - 4G/5G
  - Offline mode
  - Network switching

### Play Store Setup (TODO)

- [ ] **Create Google Play Console Account**
  - One-time $25 fee
  - Complete developer profile

- [ ] **Store Listing**
  - [ ] App title (30 chars): "Sandpiper Car Wash"
  - [ ] Short description (80 chars)
  - [ ] Full description (4000 chars)
  - [ ] Category: Lifestyle / Services
  - [ ] Contact email
  - [ ] Privacy policy URL

- [ ] **Content Rating**
  - Complete questionnaire
  - Expected: E for Everyone

- [ ] **Pricing & Distribution**
  - Set price (free/paid)
  - Select countries
  - Age restrictions (if any)

- [ ] **App Bundle**
  - Build AAB: `./gradlew bundleRelease`
  - Upload to Play Console
  - Complete release notes

## 🚀 Build & Deploy Commands

### Development

```bash
# Install dependencies
npm install

# Build and sync
npm run build:android

# Open in Android Studio
npm run cap:open:android

# Run on device
# Click Play button in Android Studio
```

### Production

```bash
# Build Next.js
npm run build

# Sync to Android
npm run cap:sync

# Build release APK
cd android
./gradlew assembleRelease

# Build AAB for Play Store
./gradlew bundleRelease
```

## 📊 App Size Targets

| Metric | Target | Current |
|--------|--------|---------|
| **APK Size** | < 50MB | TBD |
| **AAB Size** | < 30MB | TBD |
| **Install Size** | < 100MB | TBD |
| **Cold Start** | < 3s | TBD |

## 🔧 Optimization Checklist

- [ ] **Image Optimization**
  - Compress all images
  - Use WebP format where possible
  - Implement lazy loading

- [ ] **Code Splitting**
  - Next.js automatic code splitting
  - Lazy load heavy components

- [ ] **Caching**
  - API response caching
  - Image caching
  - Service worker for offline

- [ ] **Bundle Analysis**
  ```bash
  npm install -g webpack-bundle-analyzer
  npm run build
  npx next-bundle-analyzer
  ```

## 📱 Device Compatibility

### Minimum Requirements

- Android 8.0 (API 26) or higher
- 2GB RAM minimum
- 100MB free storage
- GPS capability (for washer app)

### Tested Devices

- [ ] Samsung Galaxy S21+
- [ ] Google Pixel 6+
- [ ] OnePlus 9+
- [ ] Xiaomi Mi 11+
- [ ] Huawei P40+

## 🔐 Privacy & Compliance

- [ ] **Privacy Policy**
  - Create and host
  - Link in Play Store listing
  - Must cover: location, camera, notifications

- [ ] **Permissions Declaration**
  - Location: "For tracking washer location during bookings"
  - Camera: "For profile pictures and booking photos"
  - Notifications: "For booking updates and reminders"

- [ ] **Data Safety Form** (Play Store)
  - Complete in Play Console
  - Disclose data collection
  - Explain data usage

- [ ] **GDPR Compliance** (if EU users)
  - Consent mechanism
  - Data deletion option
  - Privacy policy

## 🐛 Known Issues

| Issue | Severity | Status | Notes |
|-------|----------|--------|-------|
| None yet | - | - | Initial release |

## 📞 Support & Maintenance

### Monitoring

- [ ] **Crashlytics Setup**
  - Add Firebase SDK
  - Enable crash reporting
  - Set up alerts

- [ ] **Analytics**
  - Google Analytics or Mixpanel
  - Track key events
  - Monitor user flows

### Update Strategy

- **Weekly**: Bug fixes and minor improvements
- **Monthly**: Feature updates
- **Quarterly**: Major updates with new features

### Support Channels

- Email: support@sandpiper.com
- In-app feedback form
- Play Store reviews monitoring

## 🎉 Launch Checklist

- [ ] All tests passing
- [ ] All assets created
- [ ] Backend configured for production
- [ ] Keystore generated and secured
- [ ] Play Store listing complete
- [ ] Privacy policy published
- [ ] AAB uploaded
- [ ] Release notes written
- [ ] App submitted for review
- [ ] Marketing materials ready
- [ ] Support team briefed

---

**Last Updated**: $(date)
**Version**: 1.0.0
**Status**: Ready for Testing
