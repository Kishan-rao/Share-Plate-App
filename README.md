# SharePlate

**SharePlate** is a role-based Android application designed to bridge the gap between food donors and those in need. By connecting donors (restaurants, events, individuals) with receivers (NGOs, shelters) and volunteer transporters, we aim to reduce food waste and provide immediate relief through a time-sensitive logistics network.

## 🚀 Key Features

- **Role-Based Access**: Specialized dashboards for **Donors**, **Receivers (NGOs/Shelters)**, **Transporters**, and **Admins**.
- **Real-Time Listings**: 2-hour auto-expiring food postings to ensure food safety and freshness.
- **Proximity-Based Discovery**: Google Maps integration to find nearby listings and optimize logistics.
- **Live Tracking**: Coordination between donors, claimers, and transporters for seamless hand-offs.

## 🛠 Tech Stack

- **Languge**: Kotlin
- **UI Framework**: Jetpack Compose
- **Architecture**: MVVM + Dagger Hilt (Dependency Injection)
- **Backend**: Firebase Authentication & Cloud Firestore
- **Maps**: Google Maps SDK (Maps Compose)

## 📁 Project Structure

```text
app/src/main/java/com/shareplate/app/
├── data/           # Repositories & Data Sources (Firebase)
├── di/             # Dagger Hilt Modules
├── domain/         # Models & Business Logic
├── ui_features/    # UI Components, Screens & ViewModels
│   ├── auth/       # Login & Registration
│   └── navigation/ # App Routing
└── utils/          # Constants, Formatters & Extensions
```

## ⚙️ Setup Instructions

### Prerequisites
- Android Studio Iguana (or newer)
- A Google Cloud Platform project with Maps SDK for Android enabled.
- A Firebase project with Authentication (Email/Password) and Firestore enabled.

### Local Setup
1. **Clone the repository**:
   ```bash
   git clone https://github.com/Kishan-rao/Share-Plate-App.git
   ```
2. **Add Firebase**: 
   - Download your `google-services.json` from the Firebase Console and place it in the `app/` directory.
3. **Configure Maps API**:
   - Create a file named `local.properties` in the root directory (if it doesn't exist).
   - Add your API key: `MAPS_API_KEY=YOUR_API_KEY_HERE`.
4. **Sync Gradle**: Open the project in Android Studio and perform a Gradle sync.

## 🤝 Contributing

This is a group project for our final year major project. Contributors are welcome!
1. Fork the project.
2. Create your feature branch (`git checkout -b feature/AmazingFeature`).
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`).
4. Push to the branch (`git push origin feature/AmazingFeature`).
5. Open a Pull Request.

## 📜 License

Distributed under the MIT License. See `LICENSE` for more information.
