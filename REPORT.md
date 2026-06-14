# TuringLab Mini Rapor

## 1. Giris

TuringLab, tek seritli deterministik Turing makinelerini dosyadan okuyup
calistiran bir Python paketidir. Projenin ana amaci, kuramsal olarak tanimlanan
bir Turing makinesini somut ve test edilebilir bir yazilim nesnesine cevirmekti.
Bu nedenle sadece "dogru ciktiyi bulmak" yerine, makinenin calisma surecini
olusturan temel kavramlari acik bicimde modellemeye odaklandim: durum, serit,
kafa konumu, gecis fonksiyonu, kabul/ret durumlari ve calisma gecmisi.

Bu proje benim icin iki acidan faydali oldu. Birincisi, Turing makinesi
tanimindaki soyut ogelerin programlama tarafinda neye karsilik geldigini daha
net gordum. Ikincisi, kucuk gorunen bir gecis kuralinin bile yanlis
tasarlandiginda tum calismayi bozabilecegini fark ettim. Ozellikle tek seritli
tasarimda ileri-geri hareketler arttikca, durum isimlendirmesinin ve testlerin
onemi belirgin hale geliyor.

Teslimde bonus bolumleri bilerek eklenmedi. Bu rapor, zorunlu bolumlerdeki
motoru, dort makine tasarimini, test yaklasimini ve projenin sinirlarini
aciklamak icin hazirlandi.

## 2. Mimari

Ana kod `turinglab/tm_engine.py` icinde toplandi. Paket disaridan
`SingleTapeTM`, `Tape`, `Configuration` ve `RunResult` siniflarini sunuyor.
`SingleTapeTM` makinenin bicimsel tanimini ve calisma mantigini temsil ediyor.
`Tape` sinifi serit uzerindeki okuma/yazma islemlerinden sorumlu. `Configuration`
tek bir anda makinenin hangi durumda oldugunu, serit gorunumunu ve kafa
konumunu sakliyor. `RunResult` ise calismanin kabul edilip edilmedigini, neden
durdugunu, final seridi, adim sayisini ve tum gecmisi donduruyor.

Gecis fonksiyonu `(state, read)` anahtarina sahip bir sozluk olarak tutuluyor.
Boylece her adimda ilgili kural dogrudan bulunuyor. Bu tasarim hem okunabilir
hem de deterministik TM varsayimina uygun. Ayni `(state, read)` ikilisi icin
birden fazla gecis verilirse motor bunu hata olarak yakaliyor. Bu kontrol,
YAML dosyalarindaki gizli belirsizlikleri erken fark etmek icin onemli.

Serit icin `dict[int, str]` kullandim. Ilk akla gelen cozum liste veya string
olabilirdi, fakat ikisinin de sakincalari var. String immutable oldugu icin her
yazma isleminde yeni string uretmek gerekir. Liste ise negatif indekslerde
Python'un normal liste davranisina takilir; `tape[-1]` sola tasma degil,
listenin son elemanidir. Sparse sozluk kullaninca hem bos hucreleri bellekte
tutmuyorum hem de negatif hucreleri dogal bicimde destekleyebiliyorum. Blank
sembol olarak gorunur bir karakter olan `B` secildi. Bir hucreye blank
yazildiginda o hucre sozlukten siliniyor; bu da seridin gereksiz buyumesini
engelliyor.

Kafa sola tasarsa calismayi hata olarak durdurmadim. Bunun yerine negatif
hucreleri destekleyen bir serit modeli kullandim ve bu karari README icinde
belirttim. Bu ozellikle `binary_increment.yaml` gibi sola yeni anlamli bit
yazabilen makinelerde daha esnek bir davranis sagliyor. Bu karar PDF'de
ogrenciye bir tercih olarak birakildigi icin, onemli olan davranisi acikca
dokumante etmekti.

Makine dosyalari `.yaml` uzantili olsa da JSON-uyumlu bicimde yazildi. Ders
ortami icin `PyYAML` bagimliligi `requirements.txt` icinde yer aliyor. Bununla
birlikte PyYAML kurulu olmayan bir ortamda dosyalar standart `json` moduluyle de
okunabiliyor. Bu tercih, projeyi yerel olarak daha kolay denenebilir hale
getirdi. Kodun geri kalaninda standart kutuphane agirlikli gittim:
`dataclasses`, `argparse`, `json`, `pathlib` ve tip ipuclari kullanildi.

## 3. Tasarlanan TM'ler

Zorunlu makineler `machines/` klasorunde duruyor:
`unary_to_binary.yaml`, `binary_compare.yaml`, `string_copy.yaml` ve
`student_choice.yaml`. Her dosyada artik dogrudan gecis kurallari bulunuyor;
Python tarafinda bu makineler icin ozel kisayol veya hazir hesaplama fonksiyonu
kullanilmiyor. Bu, PDF'deki "algoritmadan delta kurallarina cevirme" beklentisi
acisindan en kritik kisimdi.

`unary_to_binary.yaml`, unary girdiyi ikili gosterime ceviriyor. Yuksek seviyede
makine, unary kisimdaki her `1` icin sag tarafta tutulan binary sayaci bir
artiriyor. Bunun icin `#` ayiraci, `X` ise islenmis unary sembolunu gostermek
icin kullanildi. Bos girdi icin sonuc `0` olarak kabul edildi. Bu karar,
"hic 1 yoksa sayi 0'dir" yorumuna dayaniyor.

`binary_compare.yaml`, `sol#sag` bicimindeki iki ikili sayiyi karsilastiriyor.
Soldaki sayi sagdakinden buyukse kabul ediyor; esit veya kucukse reddediyor.
Tek seritte bu islem iki asamada yapildi. Once uzunluklar esleniyor. Solda
eslenecek bit kalmis ama sagda kalmamissa sol sayi daha uzundur ve kabul edilir.
Sagda fazladan bit kalirsa veya uzunluklar esit cikarsa ikinci asamaya gecilir.
Esit uzunlukta ise soldan saga ilk farkli bit aranir; `1` ve `0` farki soldaki
lehineyse kabul, tersi durumda ret olur. Bu makine en fazla durum iceren
tasarim oldu, cunku hem uzunluk esleme hem de leksikografik karsilastirma icin
ayri isaretleyiciler gerekti.

`string_copy.yaml`, `a` ve `b` alfabesindeki girdiyi kopyalayarak
`girdi#girdi` bicimine getiriyor. Klasik strateji, soldaki islenmemis sembolu
isaretlemek, ayiracin sagina gidip ayni sembolu sona yazmak, sonra tekrar sola
donmek. `A` sembolu islenmis `a`, `C` sembolu islenmis `b` icin kullanildi.
Butun kaynak semboller islendikten sonra isaretler geri aciliyor ve makine
kabul ediyor. Bos girdi icin cikti `#` oluyor; iki taraf da bos oldugu halde
kopya bicimi korunmus oluyor.

`student_choice.yaml` icin binary sayinin 4'e bolunebilirligini test eden
makineyi sectim. Bu problem tek seritte nispeten sade ama anlamli bir secim:
ikili bir sayinin 4'e bolunmesi icin son iki bitinin `00` olmasi gerekir.
Makine seridin sonuna kadar gidiyor, son biti ve ondan onceki biti kontrol
ediyor. `0` girdisini kabul ettim, bos girdiyi ise gecerli binary sayi olarak
gormedigim icin reddettim.

Ek olarak `binary_increment.yaml`, `unary_increment.yaml` ve `even_a.yaml`
dosyalari motoru farkli basit makinelerle test etmek icin eklendi. Bunlar
zorunlu dort tasarimin yerine gecmiyor; motorun genel gecis tablosu mantigini
daha kolay dogrulamak icin yardimci ornekler.

## 4. Test Yaklasimi

Testler `tests/test_tm_engine.py` ve `tests/test_machines.py` icinde toplandi.
Motor testlerinde binary increment, unary increment ve even-a gibi daha kucuk
makineler kullanildi. Bu testler `history` kaydini, kabul/ret davranisini,
timeout durumunu, hatali makine dosyasi yuklemesini ve verbose modun calismasini
kontrol ediyor.

Makine testlerinde zorunlu dort tasarim ayri ayri deneniyor. Her makine icin
normal kabul durumlari, ret durumlari ve kenar durumlar secildi. Ornegin
`binary_compare` icin `10#1` kabul, `1#10`, `101#101`, `0#1` ve `10#` ret
ediliyor. `string_copy` icin bos girdi, tek karakterli girdiler ve daha uzun
karisik girdiler var. `student_choice` icin hem 4'e bolunen hem de bolunmeyen
binary girdiler deneniyor.

Testleri `unittest` ile yazdim; bu testler pytest tarafindan da kesfedilebilir.
Bu tercih, ortamda pytest kurulu olmasa bile en azindan standart Python ile
testlerin calismasini sagliyor. Yerel kontrol icin `python3 -m unittest
discover -s tests` komutu kullanildi ve testler basariyla gecti.

## 5. Kavramsal Tartisma

Halting problemini TuringLab icinde genel olarak cozmek mumkun degildir.
TuringLab bir makinenin belirli bir girdi uzerindeki calismasini simule eder;
yani belirli bir adim sinirina kadar ne oldugunu gosterebilir. Fakat her makine
ve her girdi icin durup durmayacagini kesin olarak soyleyen genel bir algoritma
yazmak, klasik halting problemiyle ayni engele takilir.

Bu projedeki `max_steps` parametresi bu ayrimi guzel gosteriyor. `max_steps`
pratik bir koruma mekanizmasidir; sonsuz donguye giren veya cok uzun calisan
makineleri sinirlamak icin kullanilir. Fakat bir calismanin `timeout` ile
bitmesi, o makinenin asla durmayacagini kanitlamaz. Sadece belirlenen sinir
icinde durmadigini soyler. Bu nedenle `timeout`, matematiksel anlamda bir
"karar" degil, muhendislik anlaminda bir "kaynak siniri" sonucudur.

TuringLab'i evrensel Turing makinesi fikrine dogru genisletmek teorik olarak
ilginc olurdu. Bunun icin bir makinenin tanimini serit uzerinde kodlamak ve
baska bir makinenin bu tanimi okuyup simule etmesini saglamak gerekir. Bu proje
o noktaya gitmiyor, fakat YAML'den makine okuma fikri bu dusunceye kucuk bir
benzerlik tasiyor: makine tanimi veri olarak disarida duruyor, motor ise bu
tanimi yorumlayarak calisiyor.

Modern bir programlama dili ile Turing makinesi arasindaki bosluk da projede
hissediliyor. Python'da bir sayiyi `int(left, 2)` ile karsilastirmak cok kolay
olurdu. Fakat tek seritli TM'de ayni davranis icin isaretleme, serit uzerinde
geri donme, ayirac bulma ve her durumu acikca yazma gerekiyor. Bu fark,
programlama dillerinin bize ne kadar cok soyutlama sundugunu gosteriyor.

## 6. Sinirlar ve Ileri Calisma

Bu teslimde bonus bolumu yoktur. Dolayisiyla cok seritli TM, nondeterministic TM
ve gorsellestirici modulleri eklenmedi. Bilerek sadece zorunlu bolumlere
odaklandim. Bu karar, projenin daha dar ama tamamlanabilir bir kapsamda kalmasini
sagladi.

Bir hafta daha olsaydi ilk olarak YAML dogrulamasini daha ayrintili hale
getirirdim. Su anda bilinmeyen durumlar, gecersiz semboller ve hatali hareketler
yakalanabiliyor; fakat daha kullanici dostu hata mesajlari yazilabilir. Ornegin
hangi satirdaki gecisin sorunlu oldugunu belirtmek debug surecini hizlandirirdi.

Ikinci olarak testleri daha da genisletirdim. Ozellikle `binary_compare` icin
bastaki sifirlar gibi belirsiz girdiler hakkinda net bir politika yazip buna
uygun testler eklemek iyi olurdu. Su an makine normal binary girdi varsayimina
gore tasarlandi. Teslim sartnamesinde bu ayrinti acik olmadigi icin temel
durumlara odaklandim.

Ucuncu olarak verbose ciktiyi tablo biciminde daha okunur hale getiren ek bir
komut yazilabilir. Su an PDF'in istedigi gibi kafa konumu koseli parantezle
gosteriliyor. Fakat uzun makinelerde onlarca adim cikinca daha hizli takip icin
adim, durum, okunan sembol, yazilan sembol ve hareket alanlarini hizali gosteren
bir cikti yararli olurdu.

## 7. Kaynakca

- Ders el kitabi: TuringLab Ogrenci El Kitabi
- Python resmi dokumantasyonu: `dataclasses`, `argparse`, `json`, `pathlib`
- PyYAML dokumantasyonu
