import configparser
from pathlib import Path
import pyodbc


class PropertyUtil:
    @staticmethod
    def _default_properties_path() -> Path:
        root_dir = Path(__file__).resolve().parent.parent
        config_file = root_dir / "config" / "db.properties"
        if config_file.exists():
            return config_file
        return root_dir / "db.properties"

    @staticmethod
    def get_properties(filepath: str | Path | None = None) -> dict[str, str]:
        target = Path(filepath) if filepath else PropertyUtil._default_properties_path()
        parser = configparser.ConfigParser(allow_no_value=True)
        with target.open("r", encoding="utf-8") as fh:
            raw_text = fh.read()

        if "[" in raw_text:
            parser.read_string(raw_text)
            if "database" in parser:
                cfg = parser["database"]
            else:
                sections = parser.sections()
                cfg = parser[sections[0]] if sections else parser["DEFAULT"]
        else:
            parser.read_string("[DEFAULT]\n" + raw_text)
            cfg = parser["DEFAULT"]

        installed = pyodbc.drivers()
        default_driver = (
            "ODBC Driver 18 for SQL Server"
            if "ODBC Driver 18 for SQL Server" in installed
            else "ODBC Driver 17 for SQL Server"
            if "ODBC Driver 17 for SQL Server" in installed
            else "SQL Server"
        )
        return {
            "hostname": (cfg.get("hostname") or cfg.get("host") or "localhost").strip(),
            "port": (cfg.get("port") or "1433").strip(),
            "database": (cfg.get("database") or "FoodExpressDB").strip(),
            "username": (cfg.get("username") or "").strip(),
            "password": (cfg.get("password") or "").strip(),
            "driver": (cfg.get("driver") or default_driver).strip(),
            "trusted_connection": (cfg.get("trusted_connection") or "yes").strip().lower(),
            "trust_server_certificate": (cfg.get("trust_server_certificate") or "yes").strip().lower(),
        }

    @staticmethod
    def get_property_string(filepath: str | Path | None = None) -> str:
        props = PropertyUtil.get_properties(filepath)
        host = props["hostname"]
        port = props["port"]
        server = f"{host},{port}" if port and host.lower() != "localhost" else host
        parts = [
            f"DRIVER={{{props['driver']}}}",
            f"SERVER={server}",
            f"DATABASE={props['database']}",
        ]
        if props["username"] and props["password"]:
            parts.append(f"UID={props['username']}")
            parts.append(f"PWD={props['password']}")
        elif props["trusted_connection"] in ("1", "true", "yes"):
            parts.append("Trusted_Connection=yes")
        if "18" in props["driver"] and props["trust_server_certificate"] in ("1", "true", "yes"):
            parts.append("TrustServerCertificate=yes")
        return ";".join(parts) + ";"