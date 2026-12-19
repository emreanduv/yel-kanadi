import UIKit
import Capacitor

@UIApplicationMain
class AppDelegate: UIResponder, UIApplicationDelegate {

    var window: UIWindow?

    func application(_ application: UIApplication, didFinishLaunchingWithOptions launchOptions: [UIApplication.LaunchOptionsKey: Any]?) -> Bool {
        SesKoruyucu.shared.baslat() // ses koruyucu: arka plandan dönünce ses geri gelsin
        application.isIdleTimerDisabled = true // ekran uyanık kalsın
        return true
    }

    func applicationWillResignActive(_ application: UIApplication) {
        // Sent when the application is about to move from active to inactive state. This can occur for certain types of temporary interruptions (such as an incoming phone call or SMS message) or when the user quits the application and it begins the transition to the background state.
        // Use this method to pause ongoing tasks, disable timers, and invalidate graphics rendering callbacks. Games should use this method to pause the game.
    }

    func applicationDidEnterBackground(_ application: UIApplication) {
        // Use this method to release shared resources, save user data, invalidate timers, and store enough application state information to restore your application to its current state in case it is terminated later.
        // If your application supports background execution, this method is called instead of applicationWillTerminate: when the user quits.
    }

    func applicationWillEnterForeground(_ application: UIApplication) {
        // Called as part of the transition from the background to the active state; here you can undo many of the changes made on entering the background.
    }

    func applicationDidBecomeActive(_ application: UIApplication) {
        application.isIdleTimerDisabled = true
        // Restart any tasks that were paused (or not yet started) while the application was inactive. If the application was previously in the background, optionally refresh the user interface.
    }

    func applicationWillTerminate(_ application: UIApplication) {
        // Called when the application is about to terminate. Save data if appropriate. See also applicationDidEnterBackground:.
    }

    func application(_ app: UIApplication, open url: URL, options: [UIApplication.OpenURLOptionsKey: Any] = [:]) -> Bool {
        // Called when the app was launched with a url. Feel free to add additional processing here,
        // but if you want the App API to support tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(app, open: url, options: options)
    }

    func application(_ application: UIApplication, continue userActivity: NSUserActivity, restorationHandler: @escaping ([UIUserActivityRestoring]?) -> Void) -> Bool {
        // Called when the app was launched with an activity, including Universal Links.
        // Feel free to add additional processing here, but if you want the App API to support
        // tracking app url opens, make sure to keep this call
        return ApplicationDelegateProxy.shared.application(application, continue: userActivity, restorationHandler: restorationHandler)
    }

}

// MARK: Mr. Anduv! ses koruyucu başı (22 Kas 2026; kaynak: emreanduv/kervan-yolu)
// Arka plandan (başka uygulama, bildirim, kilit ekranı, arama) dönünce ses geri gelsin.
// Bildirim tabanlı: sahne (SceneDelegate) yaşam döngüsünde applicationDidBecomeActive çağrılmadığı için.
import AVFoundation
import WebKit
// v4 (16 Ara 2026, G140): dışarıda müzik (Spotify, YouTube) çalıyorsa web'e bildirir; oyun müziğini susturur, efektler karışarak çalar.
final class SesKoruyucu: NSObject {
    static let shared = SesKoruyucu()
    private var basladi = false
    func baslat() {
        guard !basladi else { return }
        basladi = true
        oturumuAc()
        webeDisSes()
        let nc = NotificationCenter.default
        nc.addObserver(self, selector: #selector(dondu), name: UIApplication.didBecomeActiveNotification, object: nil)
        nc.addObserver(self, selector: #selector(dondu), name: UIApplication.willEnterForegroundNotification, object: nil)
        nc.addObserver(self, selector: #selector(dondu), name: AVAudioSession.mediaServicesWereResetNotification, object: nil)
        nc.addObserver(self, selector: #selector(kesinti(_:)), name: AVAudioSession.interruptionNotification, object: nil)
        nc.addObserver(self, selector: #selector(disSesDegisti), name: AVAudioSession.silenceSecondaryAudioHintNotification, object: nil)
    }
    // Dışarıda (başka uygulamada) ses çalıyor mu? (G140 kendi müziğinle oyna)
    // v5.1 (19 Ara 2026): yalnız secondaryAudioShouldBeSilencedHint. isOtherAudioPlaying karışan her seste
    // (oyunun kendi web sesi, sistem sesleri) "evet" deyip takılıyordu; oyun müziği susuyordu (Malazgirt 2.5.3).
    func disSesVar() -> Bool {
        return AVAudioSession.sharedInstance().secondaryAudioShouldBeSilencedHint
    }
    private var sonDisSes: Bool? = nil
    private var denetimSaati: Timer? = nil
    @objc func disSesDegisti() { webeDisSes() }
    func webeDisSes() {
        for gecikme in [0.0, 0.8, 2.5] {
            DispatchQueue.main.asyncAfter(deadline: .now() + gecikme) { self.disSesGonder(zorla: true) }
        }
        // Uygulama açıkken değer takılı kalmasın: 2 sn'de bir bakılır, yalnız değişince web'e gönderilir
        if denetimSaati == nil {
            denetimSaati = Timer.scheduledTimer(withTimeInterval: 2.0, repeats: true) { [weak self] _ in
                guard UIApplication.shared.applicationState == .active else { return }
                self?.disSesGonder(zorla: false)
            }
        }
    }
    private func disSesGonder(zorla: Bool) {
        let d = disSesVar()
        if !zorla && d == sonDisSes { return }
        sonDisSes = d
        let v = d ? "true" : "false"
        webViews().forEach { $0.evaluateJavaScript("window.sesKurtarDisSes&&window.sesKurtarDisSes(\(v))", completionHandler: nil) }
    }
    func oturumuAc() {
        let o = AVAudioSession.sharedInstance()
        try? o.setCategory(.playback, mode: .default, options: [.mixWithOthers])
        try? o.setActive(true)
    }
    @objc func dondu() {
        UIApplication.shared.isIdleTimerDisabled = true // ekran uyanık kalsın
        oturumuAc()
        webeDisSes()
        webeHaberVer()
    }
    @objc func kesinti(_ n: Notification) {
        guard let v = n.userInfo?[AVAudioSessionInterruptionTypeKey] as? UInt,
              let t = AVAudioSession.InterruptionType(rawValue: v), t == .ended else { return }
        dondu()
    }
    private func webViews() -> [WKWebView] {
        var sonuc: [WKWebView] = []
        func tara(_ vc: UIViewController?) {
            guard let vc = vc else { return }
            if let b = vc as? CAPBridgeViewController, let w = b.bridge?.webView, !sonuc.contains(where: { $0 === w }) { sonuc.append(w) }
            vc.children.forEach { tara($0) }
            tara(vc.presentedViewController)
        }
        var pencereler: [UIWindow] = []
        for s in UIApplication.shared.connectedScenes { if let ws = s as? UIWindowScene { pencereler += ws.windows } }
        if let w = UIApplication.shared.delegate?.window ?? nil { pencereler.append(w) }
        pencereler.forEach { tara($0.rootViewController) }
        return sonuc
    }
    func webeHaberVer() {
        for gecikme in [0.25, 1.0] {
            DispatchQueue.main.asyncAfter(deadline: .now() + gecikme) {
                self.webViews().forEach { $0.evaluateJavaScript("window.sesKurtar&&window.sesKurtar()", completionHandler: nil) }
            }
        }
    }
}
// MARK: Mr. Anduv! ses koruyucu sonu

// MARK: - Tam Sürüm (StoreKit 2) — Kervan Yolu'ndaki NativePurchases arayüzüyle aynı
// Ürün: com.anduv.yelkanadi.tamsurum (tek seferlik, tüketilmeyen). Sunucu yok, veri gönderilmez.
import StoreKit

@objc(NativePurchasesPlugin)
public class NativePurchasesPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "NativePurchasesPlugin"
    public let jsName = "NativePurchases"
    public let pluginMethods: [CAPPluginMethod] = [
        CAPPluginMethod(name: "getProducts", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "purchaseProduct", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "restorePurchases", returnType: CAPPluginReturnPromise),
        CAPPluginMethod(name: "getPurchases", returnType: CAPPluginReturnPromise)
    ]
    private var updates: Task<Void, Never>?

    override public func load() {
        updates = Task.detached {
            for await result in Transaction.updates {
                if case .verified(let t) = result { await t.finish() }
            }
        }
    }

    @objc func getProducts(_ call: CAPPluginCall) {
        let ids = call.getArray("productIdentifiers", String.self) ?? []
        Task {
            do {
                let ps = try await Product.products(for: ids)
                call.resolve(["products": ps.map { p -> [String: Any] in
                    ["identifier": p.id, "title": p.displayName, "description": p.description,
                     "priceString": p.displayPrice, "price": NSDecimalNumber(decimal: p.price).doubleValue]
                }])
            } catch { call.reject(error.localizedDescription) }
        }
    }

    @objc func purchaseProduct(_ call: CAPPluginCall) {
        guard let id = call.getString("productIdentifier") else { call.reject("productIdentifier gerekli"); return }
        Task {
            do {
                guard let p = try await Product.products(for: [id]).first else { call.reject("Ürün bulunamadı"); return }
                let r = try await p.purchase()
                switch r {
                case .success(let v):
                    switch v {
                    case .verified(let t):
                        await t.finish()
                        call.resolve(["transactionId": String(t.id), "productIdentifier": t.productID])
                    case .unverified(_, let e):
                        call.reject("Doğrulanamadı: \(e.localizedDescription)")
                    }
                case .userCancelled: call.reject("cancelled")
                case .pending: call.reject("pending")
                @unknown default: call.reject("unknown")
                }
            } catch { call.reject(error.localizedDescription) }
        }
    }

    @objc func restorePurchases(_ call: CAPPluginCall) {
        Task { try? await AppStore.sync(); call.resolve() }
    }

    @objc func getPurchases(_ call: CAPPluginCall) {
        Task {
            var out: [[String: Any]] = []
            for await r in Transaction.currentEntitlements {
                if case .verified(let t) = r, t.revocationDate == nil {
                    out.append(["productIdentifier": t.productID, "transactionId": String(t.id), "purchaseState": "PURCHASED"])
                }
            }
            // Oyun ilk günlerde ücretli (build 1) yayındaydı: o dönemde indirenler Tam Sürüm'ü zaten almış sayılır.
            if #available(iOS 16.0, *), out.isEmpty {
                if let r = try? await AppTransaction.shared, case .verified(let a) = r,
                   a.environment == .production, a.originalAppVersion == "1" {
                    out.append(["productIdentifier": "com.anduv.yelkanadi.tamsurum", "transactionId": "ilk-surum", "purchaseState": "PURCHASED"])
                }
            }
            call.resolve(["purchases": out])
        }
    }
}

// Puan ver: Apple'ın kendi puanlama penceresi (eski in-app-review eklentisinin yerine, aynı JS adı)
@objc(InAppReviewPlugin)
public class InAppReviewPlugin: CAPPlugin, CAPBridgedPlugin {
    public let identifier = "InAppReviewPlugin"
    public let jsName = "InAppReview"
    public let pluginMethods: [CAPPluginMethod] = [CAPPluginMethod(name: "requestReview", returnType: CAPPluginReturnPromise)]
    @objc func requestReview(_ call: CAPPluginCall) {
        DispatchQueue.main.async {
            if let scene = UIApplication.shared.connectedScenes.first(where: { $0.activationState == .foregroundActive }) as? UIWindowScene {
                SKStoreReviewController.requestReview(in: scene)
            }
            call.resolve()
        }
    }
}

class MainViewController: CAPBridgeViewController {
    override open func capacitorDidLoad() {
        bridge?.registerPluginInstance(NativePurchasesPlugin())
        bridge?.registerPluginInstance(InAppReviewPlugin())
    }
}
