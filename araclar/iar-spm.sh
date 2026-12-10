#!/usr/bin/env bash
# @capacitor-community/in-app-review 6.0.0 yalnız CocoaPods ile gelir; bu proje SPM kullanır.
# npm ci'den SONRA, npx cap sync ios'tan ÖNCE çalıştır: eklentiye SPM paket tanımı ve
# Swift (CAPBridgedPlugin) kaynağı ekler. Davranış aynı: SKStoreReviewController.requestReview().
set -euo pipefail
cd "$(dirname "$0")/.."
D=node_modules/@capacitor-community/in-app-review
[ -d "$D" ] || { echo "in-app-review yok"; exit 1; }
mkdir -p "$D/ios/Sources/InAppReviewPlugin"
cat > "$D/Package.swift" <<'P'
// swift-tools-version: 5.9
import PackageDescription

let package = Package(
    name: "CapacitorCommunityInAppReview",
    platforms: [.iOS(.v15)],
    products: [
        .library(name: "CapacitorCommunityInAppReview", targets: ["InAppReviewPlugin"])
    ],
    dependencies: [
        .package(url: "https://github.com/ionic-team/capacitor-swift-pm.git", from: "6.0.0")
    ],
    targets: [
        .target(
            name: "InAppReviewPlugin",
            dependencies: [
                .product(name: "Capacitor", package: "capacitor-swift-pm"),
                .product(name: "Cordova", package: "capacitor-swift-pm")
            ],
            path: "ios/Sources/InAppReviewPlugin")
    ]
)
P
cat > "$D/ios/Sources/InAppReviewPlugin/InAppReviewPlugin.swift" <<'S'
import Foundation
import Capacitor
import StoreKit

@objc(InAppReviewPlugin)
public class InAppReviewPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "InAppReviewPlugin"
    public let jsName = "InAppReview"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "requestReview", returnType: CAPPluginReturnPromise)
    ]

    @objc func requestReview(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if let scene = UIApplication.shared.connectedScenes
                .first(where: { $0.activationState == .foregroundActive }) as? UIWindowScene {
                SKStoreReviewController.requestReview(in: scene)
            } else {
                SKStoreReviewController.requestReview()
            }
            call.resolve()
        }
    }
}
S
echo "in-app-review SPM hazır"
