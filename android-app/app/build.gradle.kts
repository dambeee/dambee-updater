plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}
android {
    namespace = "com.dambee.schedulewidget"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.dambee.schedulewidget"
        minSdk = 26
        targetSdk = 35
        versionCode = 1
        versionName = "1.0.0"
    }
}
