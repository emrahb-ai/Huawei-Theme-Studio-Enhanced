Theme Studio Sleep Decimal V2 — DENEYSEL / EXPERIMENTAL
Hedef: Theme Studio 11.0.20.310 (20.310.0), HWHD09 Galileo/Smart.
V1 Sleep_Enable yaması önceden uygulanmış olmalıdır.

1. Theme Studio'yu tamamen kapat (Görev Yöneticisi dahil).
2. ZIP içeriğini bir klasöre çıkar. Python 3.9+ gerekir.
3. Kurulu Theme Studio klasörünü Sleep_Decimal_Check.bat üzerine sürükle.
4. Kontrol başarılıysa Sleep_Decimal_Enable.bat üzerine sürükle.
5. Theme Studio'yu aç. RoyalGold_V12_OffsetOnly.hwt veya orijinal ondalık
   alanlarını koruyan bir kaynak HWT'yi yeniden import et.
   Önceki RoyalGoldExport.hwt'yi kullanma; ondalık ve birim alanları silinmiş.
6. Custom Container 1/2 Default=6 yap; Option6'nın Combined Res katmanını seç.
   Decimal Point ve Hour Unit alanlarıyla 7.3h önizlemesini kontrol et.
   Preview çalışırken değer değişimini, 0.0h, 7.3h, 12.5h durumlarını kontrol et.
7. Export HWT'yi Sleep_Export_Check.bat üzerine sürükle.
   decimal_fields_preserved=true ise XML ve BIN'de alanlar eşleşir.
   Bu test gerçek saat davranışının garantisi değildir.
8. Sorun varsa Theme Studio'yu kapat; kurulum klasörünü
   Sleep_Decimal_Restore.bat üzerine sürükle. V1 durumuna geri döner.
   V1'i kaldırmak için ancak bundan sonra önceki Sleep_Restore.bat'ı kullan.

Değiştirilenler: app.asar (main.js / renderer.js), smart-watch-spec-1.0.json,
watch-layer-mapping.json. Orijinal dosyalar *.sleep-decimal-v2.bak olarak
saklanır. SHA-256 ve tekil kod eşleşmeleri doğrulanmadan işlem yapılmaz.
Diskte en az 600 MB boş alan bırak. Başka sürümlerde kullanma.
EXE, firmware, cihaz güvenliği veya imza doğrulaması değiştirilmez.

Sınırlar: uygulama arayüzü ve gerçek export/cihaz testi henüz yapılmamıştır.
Ondalık ve saat biriminin Preview'a eklenmesi, kaynak eşleştirmesi ve
protobuf'a aktarılması için deneysel kod değişiklikleri uygulanır.
Kaynak koordinatlar değiştirilmez; önceki HWT dönüşümünde kaybolmuş alanlar
otomatik olarak yeniden üretilemez. Başka profil ve değer türleri hedeflenmez.
Kurulumun tamamı dağıtılmaz; yama kullanıcının yerel dosyalarına uygulanır.
