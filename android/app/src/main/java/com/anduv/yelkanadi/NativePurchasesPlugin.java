package com.anduv.yelkanadi;

// Tam Sürüm: Google Play Billing (tek seferlik, tüketilmez). iOS'taki NativePurchases ile aynı JS adı ve yöntemler:
// getProducts, purchaseProduct, restorePurchases, getPurchases. Satın alım yalnız onaylanır (acknowledge), asla tüketilmez (consume),
// böylece "Satın alımı geri yükle" her cihazda çalışır.

import com.android.billingclient.api.AcknowledgePurchaseParams;
import com.android.billingclient.api.BillingClient;
import com.android.billingclient.api.BillingClientStateListener;
import com.android.billingclient.api.BillingFlowParams;
import com.android.billingclient.api.BillingResult;
import com.android.billingclient.api.PendingPurchasesParams;
import com.android.billingclient.api.ProductDetails;
import com.android.billingclient.api.Purchase;
import com.android.billingclient.api.PurchasesUpdatedListener;
import com.android.billingclient.api.QueryProductDetailsParams;
import com.android.billingclient.api.QueryPurchasesParams;
import com.getcapacitor.JSArray;
import com.getcapacitor.JSObject;
import com.getcapacitor.Plugin;
import com.getcapacitor.PluginCall;
import com.getcapacitor.PluginMethod;
import com.getcapacitor.annotation.CapacitorPlugin;
import java.util.ArrayList;
import java.util.List;

@CapacitorPlugin(name = "NativePurchases")
public class NativePurchasesPlugin extends Plugin implements PurchasesUpdatedListener {

    private BillingClient client;
    private PluginCall buyCall;
    private final List<Runnable> waiting = new ArrayList<>();
    private boolean connecting = false;

    private interface Ready { void run(); void fail(String m); }

    private void ready(Ready r) {
        if (client != null && client.isReady()) { r.run(); return; }
        if (client == null) {
            client = BillingClient.newBuilder(getContext())
                .setListener(this)
                .enablePendingPurchases(PendingPurchasesParams.newBuilder().enableOneTimeProducts().build())
                .enableAutoServiceReconnection()
                .build();
        }
        synchronized (waiting) {
            waiting.add(() -> { if (client.isReady()) r.run(); else r.fail("Google Play'e bağlanılamadı"); });
            if (connecting) return;
            connecting = true;
        }
        client.startConnection(new BillingClientStateListener() {
            @Override public void onBillingSetupFinished(BillingResult res) { flush(); }
            @Override public void onBillingServiceDisconnected() { flush(); }
        });
    }

    private void flush() {
        List<Runnable> list;
        synchronized (waiting) { list = new ArrayList<>(waiting); waiting.clear(); connecting = false; }
        for (Runnable x : list) x.run();
    }

    @PluginMethod
    public void getProducts(PluginCall call) {
        JSArray ids = call.getArray("productIdentifiers");
        ready(new Ready() {
            public void fail(String m) { call.reject(m); }
            public void run() {
                List<QueryProductDetailsParams.Product> ps = new ArrayList<>();
                try {
                    for (Object o : ids.toList()) ps.add(QueryProductDetailsParams.Product.newBuilder()
                        .setProductId(String.valueOf(o)).setProductType(BillingClient.ProductType.INAPP).build());
                } catch (Exception e) { call.reject("productIdentifiers"); return; }
                client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(ps).build(), (res, result) -> {
                    List<ProductDetails> list = result != null ? result.getProductDetailsList() : null;
                    JSArray out = new JSArray();
                    if (list != null) for (ProductDetails d : list) {
                        JSObject p = new JSObject();
                        p.put("identifier", d.getProductId());
                        p.put("title", d.getName());
                        p.put("description", d.getDescription());
                        ProductDetails.OneTimePurchaseOfferDetails o = d.getOneTimePurchaseOfferDetails();
                        if (o != null) {
                            p.put("priceString", o.getFormattedPrice());
                            p.put("price", o.getPriceAmountMicros() / 1000000.0);
                            p.put("currencyCode", o.getPriceCurrencyCode());
                        }
                        out.put(p);
                    }
                    JSObject r = new JSObject(); r.put("products", out); call.resolve(r);
                });
            }
        });
    }

    @PluginMethod
    public void purchaseProduct(PluginCall call) {
        String id = call.getString("productIdentifier");
        if (id == null) { call.reject("productIdentifier"); return; }
        ready(new Ready() {
            public void fail(String m) { call.reject(m); }
            public void run() {
                List<QueryProductDetailsParams.Product> ps = new ArrayList<>();
                ps.add(QueryProductDetailsParams.Product.newBuilder().setProductId(id).setProductType(BillingClient.ProductType.INAPP).build());
                client.queryProductDetailsAsync(QueryProductDetailsParams.newBuilder().setProductList(ps).build(), (res, result) -> {
                    List<ProductDetails> list = result != null ? result.getProductDetailsList() : null;
                    if (list == null || list.isEmpty()) { call.reject("Ürün bulunamadı"); return; }
                    List<BillingFlowParams.ProductDetailsParams> pd = new ArrayList<>();
                    pd.add(BillingFlowParams.ProductDetailsParams.newBuilder().setProductDetails(list.get(0)).build());
                    BillingFlowParams fp = BillingFlowParams.newBuilder().setProductDetailsParamsList(pd).build();
                    getActivity().runOnUiThread(() -> {
                        buyCall = call;
                        BillingResult r = client.launchBillingFlow(getActivity(), fp);
                        if (r.getResponseCode() == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) {
                            buyCall = null;
                            JSObject o = new JSObject(); o.put("transactionId", "owned"); call.resolve(o);
                        } else if (r.getResponseCode() != BillingClient.BillingResponseCode.OK) {
                            buyCall = null; call.reject(r.getDebugMessage());
                        }
                    });
                });
            }
        });
    }

    @Override
    public void onPurchasesUpdated(BillingResult res, List<Purchase> purchases) {
        PluginCall c = buyCall; buyCall = null;
        int code = res.getResponseCode();
        if (code == BillingClient.BillingResponseCode.OK && purchases != null) {
            String tx = null; boolean pending = false;
            for (Purchase p : purchases) {
                if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) { ack(p); tx = p.getOrderId() != null ? p.getOrderId() : p.getPurchaseToken(); }
                else if (p.getPurchaseState() == Purchase.PurchaseState.PENDING) pending = true;
            }
            if (c == null) return;
            if (tx != null) { JSObject o = new JSObject(); o.put("transactionId", tx); c.resolve(o); }
            else c.reject(pending ? "pending" : "unknown");
        } else if (c != null) {
            if (code == BillingClient.BillingResponseCode.USER_CANCELED) c.reject("cancelled");
            else if (code == BillingClient.BillingResponseCode.ITEM_ALREADY_OWNED) { JSObject o = new JSObject(); o.put("transactionId", "owned"); c.resolve(o); }
            else c.reject(res.getDebugMessage());
        }
    }

    private void ack(Purchase p) {
        if (p.isAcknowledged()) return;
        client.acknowledgePurchase(AcknowledgePurchaseParams.newBuilder().setPurchaseToken(p.getPurchaseToken()).build(), r -> {});
    }

    @PluginMethod
    public void restorePurchases(PluginCall call) {
        ready(new Ready() {
            public void fail(String m) { call.resolve(); }
            public void run() {
                client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build(), (res, list) -> {
                    if (list != null) for (Purchase p : list) if (p.getPurchaseState() == Purchase.PurchaseState.PURCHASED) ack(p);
                    call.resolve();
                });
            }
        });
    }

    @PluginMethod
    public void getPurchases(PluginCall call) {
        ready(new Ready() {
            public void fail(String m) { call.reject(m); }
            public void run() {
                client.queryPurchasesAsync(QueryPurchasesParams.newBuilder().setProductType(BillingClient.ProductType.INAPP).build(), (res, list) -> {
                    JSArray out = new JSArray();
                    if (list != null) for (Purchase p : list) {
                        if (p.getPurchaseState() != Purchase.PurchaseState.PURCHASED) continue;
                        ack(p);
                        for (String pid : p.getProducts()) {
                            JSObject o = new JSObject();
                            o.put("productIdentifier", pid);
                            o.put("transactionId", p.getOrderId() != null ? p.getOrderId() : p.getPurchaseToken());
                            o.put("purchaseState", "PURCHASED");
                            out.put(o);
                        }
                    }
                    JSObject r = new JSObject(); r.put("purchases", out); call.resolve(r);
                });
            }
        });
    }
}
