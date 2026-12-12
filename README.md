# Skladový systém – OOP semestrální projekt

Jednoduchá webová aplikace pro evidenci skladových položek a jejich množství na jednotlivých skladovacích místech. Aplikace je vytvořena v Pythonu pomocí Flasku a SQLAlchemy. Pro ukládání dat používá SQLite.

## Funkce

- přidávání více skladových položek v jednom formuláři,
- evidence spojovacích prvků, součástí a polotovarů,
- slučování stejné položky a navyšování jejího množství,
- evidence jedné položky na více skladovacích místech,
- filtrování položek podle názvu, kategorie, materiálu, průměru a regálu,
- odebírání zásob a přesouvání zásob mezi skladovacími místy,
- zobrazení skladovacích míst včetně jejich souřadnic.

## Požadavky

- Python 3.11 nebo novější,
- balíčky uvedené v `requirements.txt`.

## Instalace a spuštění

V kořenovém adresáři projektu vytvořte a aktivujte virtuální prostředí.

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Aplikace se poté standardně otevře na adrese `http://127.0.0.1:5000`.

Při prvním spuštění se automaticky vytvoří databázové tabulky. Databázový soubor `inventory.db` vzniká v kořenovém adresáři projektu.

## Testy

Testy spustíte z kořenového adresáře projektu:

```powershell
python -m pytest -v
```

Testovací prostředí používá samostatnou dočasnou SQLite databázi nastavenou proměnnou `OOP_DATABASE_URL`; běžná databáze aplikace se testy nemění.

## Struktura projektu

- `app.py` – Flask aplikace, webové routy a zpracování formulářů,
- `classes.py` – původní objektový model skladových položek a skladovacích míst,
- `models.py` – SQLAlchemy mapování tříd na databázové tabulky,
- `database.py` – konfigurace databáze a databázových relací,
- `operations.py` – databázové operace nad položkami, zásobami a místy,
- `storage_configuration/` – konfigurace skladovacích míst a pomocné skripty,
- `templates/` – HTML šablony,
- `static/` – CSS styly,
- `tests/` – automatické testy.

## Správa skladovacích míst

Konkrétní skladovací místa se definují v `storage_configuration/storage_config.py`. Skript `storage_configuration/update_storage_locations.py` promítne změny konfigurace do databáze a zachová pozice, na kterých je evidována zásoba. Skript `storage_configuration/reset_inventory.py` kompletně smaže dosavadní databázová data a vytvoří pozice znovu; používejte jej pouze tehdy, když chcete databázi záměrně resetovat.

## Poznámka k rozsahu

Aplikace v současné podobě neimplementuje přihlašování ani oddělené role uživatelů a administrátora.
