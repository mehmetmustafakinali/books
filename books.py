import sqlite3
import csv

class Kitaplik:
    def __init__(self, db_ismi="kitaplik.db"):
        self.db_ismi = db_ismi
        self._tablo_olustur()

    def _tablo_olustur(self):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            imlec.execute('''
                CREATE TABLE IF NOT EXISTS kitaplar (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    ad TEXT NOT NULL,
                    yazar TEXT NOT NULL,
                    sayfa INTEGER,
                    durum TEXT,
                    puan INTEGER
                )
            ''')
            baglanti.commit()

    def kitap_ekle(self, ad, yazar, sayfa, durum, puan):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            imlec.execute("INSERT INTO kitaplar (ad, yazar, sayfa, durum, puan) VALUES (?, ?, ?, ?, ?)",
                          (ad, yazar, sayfa, durum, puan))
            baglanti.commit()
            print(f"\n[+] Başarılı: '{ad}' kütüphaneye eklendi.")

    def kitaplari_listele(self):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            imlec.execute("SELECT * FROM kitaplar")
            kitaplar = imlec.fetchall()
            self._ekrana_yazdir(kitaplar)

    def kitap_ara(self, arama_kelimesi):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            # % işareti SQL'de "içinde geçenler" anlamına gelir
            sorgu = f"%{arama_kelimesi}%"
            imlec.execute("SELECT * FROM kitaplar WHERE ad LIKE ? OR yazar LIKE ?", (sorgu, sorgu))
            kitaplar = imlec.fetchall()
            
            print(f"\n--- Arama Sonuçları: '{arama_kelimesi}' ---")
            self._ekrana_yazdir(kitaplar)

    def kitap_sil(self, kitap_id):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            # Önce kitabın var olup olmadığını kontrol ediyoruz
            imlec.execute("SELECT id FROM kitaplar WHERE id = ?", (kitap_id,))
            if imlec.fetchone() is None:
                print(f"\n[-] Hata: {kitap_id} ID numaralı bir kitap bulunamadı.")
                return

            imlec.execute("DELETE FROM kitaplar WHERE id = ?", (kitap_id,))
            baglanti.commit()
            print(f"\n[+] Başarılı: ID'si {kitap_id} olan kitap silindi.")

    def durum_guncelle(self, kitap_id, yeni_durum, yeni_puan):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            imlec.execute("SELECT id FROM kitaplar WHERE id = ?", (kitap_id,))
            if imlec.fetchone() is None:
                print(f"\n[-] Hata: {kitap_id} ID numaralı bir kitap bulunamadı.")
                return

            imlec.execute("UPDATE kitaplar SET durum = ?, puan = ? WHERE id = ?", (yeni_durum, yeni_puan, kitap_id))
            baglanti.commit()
            print(f"\n[+] Başarılı: Kitap güncellendi. Yeni Durum: {yeni_durum}, Yeni Puan: {yeni_puan}")

    def disa_aktar_csv(self):
        with sqlite3.connect(self.db_ismi) as baglanti:
            imlec = baglanti.cursor()
            imlec.execute("SELECT * FROM kitaplar")
            kitaplar = imlec.fetchall()

            if not kitaplar:
                print("\n[-] Dışa aktarılacak veri yok. Kütüphane boş.")
                return

            dosya_adi = "kitaplik_yedek.csv"
            # utf-8-sig: Excel'de Türkçe karakterlerin (ş, ç, ğ) bozulmasını engeller
            with open(dosya_adi, mode='w', newline='', encoding='utf-8-sig') as dosya:
                yazici = csv.writer(dosya)
                yazici.writerow(['ID', 'Kitap Adı', 'Yazar', 'Sayfa Sayısı', 'Durum', 'Puan'])
                yazici.writerows(kitaplar)
            print(f"\n[+] Başarılı: Veriler '{dosya_adi}' dosyasına aktarıldı.")

    def _ekrana_yazdir(self, kitaplar):
        # Listeleme ve Arama metotlarında kod tekrarını önlemek için yazılmış yardımcı fonksiyon
        if not kitaplar:
            print("\n[-] Herhangi bir kayıt bulunamadı.")
        else:
            print("\n" + "="*75)
            print(f"{'ID':<4} | {'KİTAP ADI':<25} | {'YAZAR':<20} | {'DURUM':<10} | {'PUAN'}")
            print("-" * 75)
            for k in kitaplar:
                # Metinler çok uzunsa tabloyu bozmaması için kısaltıyoruz (örn: 25 karakter)
                ad = k[1][:22] + "..." if len(k[1]) > 25 else k[1]
                yazar = k[2][:17] + "..." if len(k[2]) > 20 else k[2]
                print(f"{k[0]:<4} | {ad:<25} | {yazar:<20} | {k[4]:<10} | {k[5]}/10")
            print("="*75 + "\n")


# --- İNTERAKTİF TERMİNAL MENÜSÜ ---
def ana_menu():
    kutuphane = Kitaplik()

    while True:
        print("\n" + "*"*30)
        print("   KİTAP TAKİP SİSTEMİ v1.0")
        print("*"*30)
        print("1. Kitap Ekle")
        print("2. Tüm Kitapları Listele")
        print("3. Kitap Ara (Ad veya Yazar)")
        print("4. Kitap Güncelle (Okunma / Puan)")
        print("5. Kitap Sil")
        print("6. Verileri Excel'e (CSV) Aktar")
        print("0. Çıkış")
        print("*"*30)
        
        secim = input("İşlem seçiniz (0-6): ")

        if secim == '0':
            print("\nUygulamadan çıkılıyor. İyi çalışmalar.")
            break
            
        elif secim == '1':
            ad = input("Kitap Adı: ")
            yazar = input("Yazar Adı: ")
            try:
                sayfa = int(input("Sayfa Sayısı: "))
                durum = input("Durum (Okunmadı / Okunuyor / Okundu): ")
                puan = int(input("Puan (0-10): "))
                kutuphane.kitap_ekle(ad, yazar, sayfa, durum, puan)
            except ValueError:
                print("\n[-] HATA: Sayfa sayısı ve puan için sadece rakam kullanmalısınız!")

        elif secim == '2':
            kutuphane.kitaplari_listele()

        elif secim == '3':
            kelime = input("Aramak istediğiniz kitap veya yazar adını girin: ")
            kutuphane.kitap_ara(kelime)

        elif secim == '4':
            kutuphane.kitaplari_listele()
            try:
                kid = int(input("Güncellemek istediğiniz kitabın ID numarasını girin: "))
                yeni_durum = input("Yeni Durum (Okunmadı / Okunuyor / Okundu): ")
                yeni_puan = int(input("Yeni Puan (0-10): "))
                kutuphane.durum_guncelle(kid, yeni_durum, yeni_puan)
            except ValueError:
                print("\n[-] HATA: ID ve Puan girişlerinde sadece rakam kullanmalısınız!")

        elif secim == '5':
            kutuphane.kitaplari_listele()
            try:
                kid = int(input("Silmek istediğiniz kitabın ID numarasını girin: "))
                emin_mi = input("Bu kitabı silmek istediğinize emin misiniz? (E/H): ").lower()
                if emin_mi == 'e':
                    kutuphane.kitap_sil(kid)
                else:
                    print("\nSilme işlemi iptal edildi.")
            except ValueError:
                print("\n[-] HATA: Geçersiz ID formatı!")

        elif secim == '6':
            kutuphane.disa_aktar_csv()

        else:
            print("\n[-] Geçersiz seçim. Lütfen 0 ile 6 arasında bir rakam girin.")


# Uygulamayı başlatan kısım
if __name__ == "__main__":
    ana_menu()