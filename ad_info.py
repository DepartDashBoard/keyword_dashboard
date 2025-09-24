import datetime
import pandas as pd
from facebook_business.adobjects.adsinsights import AdsInsights
from facebook_business.adobjects.adaccount import AdAccount
from facebook_business.api import FacebookAdsApi
from facebook_business.adobjects.ad import Ad
from facebook_business.adobjects.adcreative import AdCreative

# api 세팅
access_token = "EAAOcApU2cEYBPvfdFflaOQBSp2wOLDP1tlhcT2JdmQAOzZCgQsevUM7ANSkMTtBwlKcQ4U1MKcff0RUDwTpZBfUDlmeCW3V10HQLQSkfgDLX3ifvgwFT5ewntyWLrZASdxg9n6P6HRe6eaY2T95Owv5z3iuKx1ZAkOAlxjrsQCIvDoDxlnTwSRZC5iULrOeuaCgXohqgmQQPm1ANpbDGRJZCqx2Lp5QCv5mdJoWAZDZD"
FacebookAdsApi.init(access_token=access_token, timeout=60)

all_rows = []

today = datetime.datetime.today()
two_months_ago = today - datetime.timedelta(days=60)

since = two_months_ago.strftime("%Y-%m-%d")
until = today.strftime("%Y-%m-%d")

# 디파트_비즈니스, 코랄리에, 완스파파 account_id
id_list = ["act_4204029286499182", "act_1073418823880031", "act_1235977341243056"]

for account_id in id_list:
    account = AdAccount(account_id)

    params = {
        "time_range": {"since": since, "until": until},
        "level": "ad",
        "fields": [
            AdsInsights.Field.ad_id,
            AdsInsights.Field.ad_name,
            AdsInsights.Field.created_time,
            AdsInsights.Field.adset_start,
            AdsInsights.Field.adset_end,
        ],
    }

    insights = account.get_insights(params=params)

    rows = []
    ad_ids = set()

    for ins in insights:
        d = dict(ins)
        ad_id = d.get(AdsInsights.Field.ad_id)
        ad_ids.add(ad_id)

        rows.append(
            {
                "account_id": account_id,
                "ad_id": ad_id,
                "ad_name": d.get(AdsInsights.Field.ad_name),
                "created_time": d.get(AdsInsights.Field.created_time),
                "adset_start": d.get("adset_start"),
                "adset_end": d.get("adset_end"),
                "date_start": d.get("date_start"),
            }
        )

    # creative 정보 매핑
    post_mapping = {}
    for ad_id in ad_ids:
        ad_obj = Ad(ad_id)
        creative = ad_obj.api_get(fields=["creative"])
        creative_id = creative.get("creative", {}).get("id")

        if creative_id:
            creative_obj = AdCreative(creative_id)
            creative_detail = creative_obj.api_get(fields=["body"])

            post_mapping[ad_id] = {
                "body": creative_detail.get("body"),
            }
        else:
            post_mapping[ad_id] = {
                "body": None,
            }

    # creative 정보 붙이기
    for r in rows:
        ad_id = r["ad_id"]
        r.update(post_mapping.get(ad_id, {}))

    all_rows.extend(rows)

df_ads_2months = pd.DataFrame(all_rows)
df_ads_2months.to_csv("./ad_2months.csv", encoding="utf-8")
