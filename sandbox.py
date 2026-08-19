import logging
import re
from typing import Any

logger = logging.getLogger(__name__)

ALLOWED_MODULES = {"pandas", "numpy", "re"}
BLOCKED_PATTERNS = [
    r"\b__import__\b",
    r"\beval\b",
    r"\bexec\b",
    r"\bcompile\b",
    r"\bopen\b",
    r"\bos\b",
    r"\bsys\b",
    r"\bsubprocess\b",
    r"\bshutil\b",
    r"\bpathlib\b",
    r"\bhttp\b",
    r"\burllib\b",
    r"\brequests\b",
    r"\bsocket\b",
    r"\bimportlib\b",
    r"\bglobals\b",
    r"\blocals\b",
    r"\bgetattr\b",
    r"\bsetattr\b",
    r"\bdelattr\b",
    r"\bvars\b",
    r"\bdir\b",
    r"\btype\b",
    r"\b__\w+__",
]

IMPORT_PATTERN = re.compile(r"^(?:from|import)\s+(\w+)", re.MULTILINE)


def _safe_import(name: str, *args: Any, **kwargs: Any) -> Any:
    """Import restreint aux modules autorisés."""
    top_level = name.split(".")[0]
    if top_level not in ALLOWED_MODULES:
        raise ImportError(f"Import interdit : {name}")
    import importlib

    return importlib.import_module(name)


def validate_code(code: str) -> tuple[bool, str]:
    """Valide que le code est sûr à exécuter.

    Returns:
        (is_valid, error_message)
    """
    for pattern in BLOCKED_PATTERNS:
        if re.search(pattern, code):
            return False, f"Opération interdite détectée : {pattern}"

    imports = IMPORT_PATTERN.findall(code)
    for module in imports:
        if module not in ALLOWED_MODULES:
            return False, f"Module interdit : {module}"

    return True, ""


def safe_exec(code: str, df: Any, pd_module: Any, np_module: Any) -> dict[str, Any]:
    """Exécute du code de nettoyage dans un environnement sandboxé.

    Args:
        code: Script Python généré par l'IA
        df: DataFrame d'entrée
        pd_module: module pandas
        np_module: module numpy

    Returns:
        Dict avec 'df' (DataFrame nettoyé) et 'success' (bool)

    Raises:
        ValueError: Si le code contient des opérations interdites
    """
    import re as re_module

    is_valid, error_msg = validate_code(code)
    if not is_valid:
        raise ValueError(f"Code non sécurisé : {error_msg}")

    safe_namespace = {
        "pd": pd_module,
        "np": np_module,
        "re": re_module,
        "df": df.copy(),
    }

    restricted_globals = {
        "__builtins__": {
            "__import__": _safe_import,
            "range": range,
            "len": len,
            "int": int,
            "float": float,
            "str": str,
            "bool": bool,
            "list": list,
            "dict": dict,
            "tuple": tuple,
            "set": set,
            "print": print,
            "enumerate": enumerate,
            "zip": zip,
            "map": map,
            "filter": filter,
            "sorted": sorted,
            "min": min,
            "max": max,
            "sum": sum,
            "abs": abs,
            "round": round,
            "isinstance": isinstance,
            "hasattr": hasattr,
            "getattr": getattr,
            "ValueError": ValueError,
            "TypeError": TypeError,
            "KeyError": KeyError,
            "IndexError": IndexError,
            "Exception": Exception,
        }
    }

    try:
        exec(code, restricted_globals, safe_namespace)
    except Exception as e:
        logger.error("Erreur lors de l'exécution du code : %s", e)
        raise

    result_df = safe_namespace.get("df")
    if result_df is None:
        raise ValueError("Le code exécuté n'a pas produit de DataFrame 'df'")

    return {"df": result_df, "success": True}
