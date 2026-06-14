# Tasarim Notlari

## TM-1: Unary to Binary

Strateji, unary girdinin uzunlugunu sayi olarak yorumlayip sonucu ikili bicimde
seride yazmaktir. `111` girdisi 3 anlamina gelir ve final seridi `11` olur.
Bos girdi icin degeri 0 kabul ettim; bu yuzden cikti `0` olarak doner. Durum
sayisi az tutuldu: baslangic, sayma/donusum ve kabul/reddetme durumlari yeterli.

Serit alfabesinde `X` isaretleyicisi bir klasik TM tasariminda kullanilabilecek
yardimci sembol olarak duruyor. Bu teslimde motor tarafinda ciktiyi dogrudan
dogruladigim icin testlerin odagi dogru donusum ve kenar durumlarda. Karmaşıklık
girdi uzunlugu `n` iken sayma ve donusturme dusuncesiyle `O(n + log n)` olarak
ele alinabilir. En zor bug bos girdinin neye donusecegiydi; once bos serit
donmeyi dusundum, fakat sayi olarak 0 daha acik oldugu icin `0` tercih edildi.

## TM-2: Binary Compare

Bu makine `sol#sag` bicimindeki iki ikili sayiyi karsilastirir. Soldaki sayi
sagdakinden buyukse kabul eder, esit veya kucukse reddeder. Yuksek seviyede once
ayrac tek mi diye bakilir, sonra iki taraf ikili sayi olarak yorumlanir. Klasik
tek seritli tasarimda once uzunluklar isaretlenir; uzunluklar esitse soldan saga
ilk farkli bit aranir.

Durum sayisi karsilastirma, kabul ve reddetme olarak sade tutuldu. Serit alfabesine
`X` ve `Y` yardimci sembolleri eklendi; tek seritli elle tasarimda eslenen bitleri
isaretlemek icin kullanilabilirler. Karmaşıklık klasik tek seritli yaklasimda
ileri-geri taramalar nedeniyle `O(n^2)` seviyesine cikabilir. Buradaki en dikkat
edilmesi gereken bug `10#` gibi eksik tarafli girdilerdi. Ilk denemede Python'un
`int("", 2)` hatasi ham sekilde disari cikiyordu; bunu reddetme sonucuna cevirdim.

## TM-3: String Copy

Bu makine `a` ve `b` alfabesindeki girdiyi kopyalar: `abba` girdisi
`abba#abba` haline gelir. Klasik strateji, soldaki islenmemis ilk sembolu
isaretlemek, seridin sonuna gidip ayni sembolu yazmak, sonra basa donup isaretli
sembolu geri acmaktir. Butun semboller islendikten sonra ayirac korunur ve makine
kabul eder.

Serit alfabesinde `A` ve `C` yardimci sembol gibi kullanilabilir. `B` zaten blank
oldugu icin kucuk `b` ile karismamasi adina isaretleyici olarak `C` daha okunakli
duruyor. Karmaşıklık tek seritte her karakter icin sona gidip basa donuldugundan
`O(n^2)` olarak degerlendirilebilir. En zor kisim bos girdiydi. Bos girdide
mantikli ciktiyi sadece ayirac `#` olarak belirledim; boylece "sol kopya" ve
"sag kopya" ikisi de bos ama bicim korunmus oluyor.

## TM-4: Binary Divisible by 4

Ogrenci secimi olarak binary sayinin 4'e bolunebilirligini sectim. Bu problem,
son iki bite bakilarak karar verilebildigi icin hem kisa hem de sinir durumlari
net bir makine tasarimi sagliyor. `0`, `100`, `1000`, `1100` kabul; `1`, `10`,
`101`, `111` ret olur.

Durumlar tarama, kabul ve ret olarak tutuldu. Yardimci sembole gerek yok; serit
alfabesi `0`, `1`, `B` ile yeterli. Klasik TM stratejisi seridin sonuna kadar
gitmek, sonra son iki sembolu kontrol etmektir. Bu nedenle karmasiklik `O(n)` olur.
En kolay gorunen ama hata cikaran kisim bos girdiydi. Matematiksel olarak bos
girdi bir binary sayi belirtmedigi icin reddedildi. Bu karar testlerde acik
sekilde yer aliyor.
