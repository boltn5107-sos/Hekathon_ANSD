import numpy as np
import pandas as pd
import pytest

import sandbox


class TestValidateCode:
    def test_safe_code_passes(self):
        code = """
import pandas as pd
import numpy as np
df['col'] = df['col'].fillna(0)
"""
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is True
        assert msg == ""

    def test_blocks_import_os(self):
        code = "import os\nos.system('rm -rf /')"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False
        assert "os" in msg

    def test_blocks_import_subprocess(self):
        code = "import subprocess\nsubprocess.run(['ls'])"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False
        assert "subprocess" in msg

    def test_blocks_eval(self):
        code = "eval('1+1')"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False
        assert "eval" in msg

    def test_blocks_exec(self):
        code = "exec('import os')"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False
        assert "exec" in msg

    def test_blocks_open(self):
        code = "f = open('file.txt')"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False

    def test_blocks_dunder_methods(self):
        code = "df.__class__"
        is_valid, msg = sandbox.validate_code(code)
        assert is_valid is False

    def test_allows_pandas(self):
        code = "import pandas as pd\ndf = pd.DataFrame()"
        is_valid, _ = sandbox.validate_code(code)
        assert is_valid is True

    def test_allows_numpy(self):
        code = "import numpy as np\narr = np.array([1,2,3])"
        is_valid, _ = sandbox.validate_code(code)
        assert is_valid is True

    def test_allows_re(self):
        code = "import re\nre.sub(r'a', 'b', 'abc')"
        is_valid, _ = sandbox.validate_code(code)
        assert is_valid is True


class TestSafeExec:
    def test_basic_cleaning(self):
        df = pd.DataFrame({"name": ["  Alice  ", " Bob "], "val": [1, 2]})
        code = "df['name'] = df['name'].str.strip()"
        result = sandbox.safe_exec(code, df, pd, np)
        assert result["success"] is True
        assert result["df"]["name"].iloc[0] == "Alice"
        assert result["df"]["name"].iloc[1] == "Bob"

    def test_does_not_mutate_original(self):
        df = pd.DataFrame({"val": [1, 2, 3]})
        code = "df = df[df['val'] > 1]"
        result = sandbox.safe_exec(code, df, pd, np)
        assert len(df) == 3
        assert len(result["df"]) == 2

    def test_blocks_dangerous_code(self):
        df = pd.DataFrame({"a": [1]})
        code = "import os\nos.system('echo hack')"
        with pytest.raises(ValueError, match="Code non"):
            sandbox.safe_exec(code, df, pd, np)

    def test_exec_error_propagates(self):
        df = pd.DataFrame({"a": [1]})
        code = "df = df['nonexistent_col']"
        with pytest.raises(Exception):
            sandbox.safe_exec(code, df, pd, np)

    def test_fillna(self):
        df = pd.DataFrame({"a": [1.0, None, 3.0]})
        code = "df['a'] = df['a'].fillna(0)"
        result = sandbox.safe_exec(code, df, pd, np)
        assert result["df"]["a"].iloc[1] == 0.0
