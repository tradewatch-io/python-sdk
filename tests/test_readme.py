"""Exercise the daily candles example without contacting TradeWatch."""
import os
from pathlib import Path
import re
import unittest
from unittest.mock import patch

import httpx


class ReadmeExample(unittest.TestCase):
    def test_daily_candles(self):
        readme = (Path(__file__).resolve().parents[1] / "README.md").read_text()
        example = re.search(r"### Daily candles.*?```python\n(.*?)```", readme, re.S)
        self.assertIsNotNone(example)

        def reply(client, request, **kwargs):
            self.assertEqual(request.headers["api-key"], "test-key")
            self.assertEqual(request.url.path, "/commodities/GOLD/ohlc")
            self.assertEqual(request.url.params["resolution"], "86400")
            self.assertLess(int(request.url.params["start"]), int(request.url.params["end"]))
            return httpx.Response(200, request=request, json={
                "symbol": "GOLD", "resolution": "86400", "items": [],
            })

        with patch.dict(os.environ, TRADEWATCH_API_KEY="test-key"), patch.object(
            httpx.Client, "send", autospec=True, side_effect=reply
        ) as send:
            exec(example.group(1), {"print": lambda *_: None})
            send.assert_called_once()
