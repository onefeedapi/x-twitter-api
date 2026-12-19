# X (Twitter) API · 哪些帖子更容易引发讨论？

Search public X posts with OneFeedAPI and compare replies per 1,000 views. The report ranks a single page, keeps the first occurrence of each post ID and places unknown rates last.

[中文接口文档](https://onefeedapi.com/zh/apis/x/posts/search/?utm_source=github&utm_medium=referral&utm_campaign=x-twitter-api) · [Search API](https://onefeedapi.com/apis/x/posts/search/?utm_source=github&utm_medium=referral&utm_campaign=x-twitter-api) · [Console](https://onefeedapi.com/console/?utm_source=github&utm_medium=referral&utm_campaign=x-twitter-api)

## Offline demo · 离线示例

Python 3.9+. The sample is synthetic and runs without a key or network access.

```sh
git clone https://github.com/onefeedapi/x-twitter-api.git
cd x-twitter-api
python3 report.py
python3 -m unittest
```

| Post | Views | Replies | Replies per 1,000 views |
|---|---:|---:|---:|
| B | 800 | 12 | 15 |
| A | 5,000 | 20 | 4 |
| C | Unknown | 3 | Unknown |

A 的回复总数更多，B 每千次浏览获得的回复更多。浏览量为零或数据缺失时，结果为 null。小样本的比率容易波动，建议同时看浏览量和回复数。用 `python3 report.py --input response.json` 分析已有的 OneFeedAPI JSON 响应。

## Optional live search · 付费查询

Install the [OneFeedAPI SDK](https://github.com/onefeedapi/onefeedapi-python) and set ONEFEED_API_KEY in a local secret manager. Check the price before running. This example limits the call to USD 0.04. Empty results and certain errors may incur a charge.

```sh
python3 -m pip install onefeedapi
python3 report.py --live "coffee" --sort latest --max-price 0.04
```

GET /v1/x/posts/search accepts a keyword or search operator such as `from:handle`. Choose `latest` or `popular` to select the page before ranking it locally. The tool reads `data.items[].metrics.comments` and `metrics.views`. It never follows a cursor automatically.

每次运行实时查询都会发起一笔新请求，最多一页。请先核对定价和预算，空结果及部分异常也可能计费。不要将密钥写入代码或提交到 GitHub。

**[X 帖子回复率](https://onefeedapi.com/apis/x/posts/search/?utm_source=github&utm_medium=referral&utm_campaign=x-twitter-api&utm_content=field_note)**

先检查曝光基数。两条帖子同样每千次浏览获 10 条回复，样本可能分别只有 100 和 10 万次浏览。

Keep the view count visible when two posts tie on replies per thousand views.
