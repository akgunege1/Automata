# TuringLab

Tek seritli deterministik Turing makinelerini calistiran kucuk bir Python paketi.
Proje, Hesaplama Kurami final odevi icin hazirlandi ve bonus bolumleri icermez.

## Kurulum

```bash
cd /Users/coguzamanege/Desktop/Main/Code/Otomata
```

```bash
python3 -m venv .venv
```

```bash
source .venv/bin/activate
```

```bash
pip install -r requirements.txt
```

Bu repodaki makine dosyalari JSON-uyumlu YAML olarak yazildigi icin PyYAML kurulu
degilken de calisir. Ders ortami icin yine de `requirements.txt` icinde PyYAML ve
pytest belirtilmistir.

## Kullanim

Once testleri calistirin:

```bash
python3 -m unittest discover -s tests
```

Binary increment ornegi:

```bash
python3 -m turinglab machines/binary_increment.yaml 1011 --verbose
```

Unary to binary ornegi:

```bash
python3 -m turinglab machines/unary_to_binary.yaml 111
```

String copy ornegi:

```bash
python3 -m turinglab machines/string_copy.yaml abba
```

Binary compare ornegi:

```bash
python3 -m turinglab machines/binary_compare.yaml '1011#1010'
```

Ogrenci secimi, binary sayinin 4'e bolunebilirligi:

```bash
python3 -m turinglab machines/student_choice.yaml 1000
```

Python API:

```python
from turinglab import SingleTapeTM, RunResult

tm = SingleTapeTM.from_yaml("machines/binary_increment.yaml")
result: RunResult = tm.run("1011", max_steps=1000, verbose=False)

print(result.accepted)
print(result.final_tape)
print(result.steps)
```

## Davranis Kararlari

Gecerli gecis yoksa `accepted=False` ve `reason="no_transition"` doner.
Accept state'e ulasilinca `reason="accept"`, reject state'e ulasilinca
`reason="reject"` olur. `max_steps` siniri asilirsa `reason="timeout"` doner.

Kafa sola tasarsa hata olarak durdurmadim. Seridi sparse `dict[int, str]` olarak
tuttugum icin negatif hucreler dogal bicimde destekleniyor. Bu karar, sol tarafa
yeni sembol yazan makineleri daha rahat ifade ediyor.

## Dosya Yapisi

```text
turinglab/
├── README.md
├── REPORT.md
├── requirements.txt
├── turinglab/
│   ├── __init__.py
│   └── tm_engine.py
├── machines/
│   ├── unary_to_binary.yaml
│   ├── binary_compare.yaml
│   ├── string_copy.yaml
│   ├── student_choice.yaml
│   ├── binary_increment.yaml
│   ├── even_a.yaml
│   └── unary_increment.yaml
├── tests/
│   ├── test_tm_engine.py
│   └── test_machines.py
└── docs/
    └── design_notes.md
```

## Test

```bash
python3 -m unittest discover -s tests
```

Pytest kuruluysa:

```bash
pytest
```

## Demo Video

Demo videosu icin yer: `docs/demo_video.mp4` veya README'ye eklenecek unlisted
YouTube linki.
