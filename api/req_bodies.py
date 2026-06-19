"""
body для запросов к API систем
"""


# За 30 дней для API Яндекс Директ
body_30_days = {
    "params": {
        "SelectionCriteria": {
        },
        "FieldNames": [
            'Date',
            'AdNetworkType',
            'Impressions',
            'WeightedImpressions',
            'Clicks',
            'Ctr',
            'Cost',
            'AvgCpc',
            'AvgEffectiveBid',
            'AvgImpressionPosition',
            'AvgTrafficVolume',
            'AvgClickPosition',
        ],
    "ReportName": 'REP_30_DAYS',
    "ReportType": "CUSTOM_REPORT",
    "DateRangeType": 'LAST_30_DAYS',
    "Format": "TSV",
    "IncludeVAT": "YES",
    "IncludeDiscount": "NO"
    }
}

# За вчера для API Яндекс Директ
body_yesterday = {
    "params": {
        "SelectionCriteria": {
        },
        "FieldNames": [
            'Date',
            'AdNetworkType',
            'CampaignType',
            'CampaignName',
            'Impressions',
            'WeightedImpressions',
            'Clicks',
            'Ctr',
            'Cost',
            'AvgCpc',
            'AvgEffectiveBid',
            'AvgImpressionPosition',
            'AvgTrafficVolume',
            'AvgClickPosition',
        ],
    "ReportName": 'REPORT_YESTERDAY',
    "ReportType": "CUSTOM_REPORT",
    "DateRangeType": 'YESTERDAY',
    "Format": "TSV",
    "IncludeVAT": "YES",
    "IncludeDiscount": "NO"
    }
}

# За 90 дней для API Яндекс Директ
body_90_days = {
    "params": {
        "SelectionCriteria": {
        },
        "FieldNames": [
            'Date',
            'AdNetworkType',
            'Impressions',
            'WeightedImpressions',
            'Clicks',
            'Ctr',
            'Cost',
            'AvgCpc',
            'AvgEffectiveBid',
            'AvgImpressionPosition',
            'AvgTrafficVolume',
            'AvgClickPosition',
        ],
    "ReportName": 'REPORT_90_DAYS',
    "ReportType": "CUSTOM_REPORT",
    "DateRangeType": 'LAST_90_DAYS',
    "Format": "TSV",
    "IncludeVAT": "YES",
    "IncludeDiscount": "NO"
    }
}

###

body_get_cost = {
    "params": {
        "SelectionCriteria": {
        },
        "FieldNames": [
            'Date',
            'Cost',
                        ],
    "ReportName": 'REPORT_COST',
    "ReportType": "CUSTOM_REPORT",
    "DateRangeType": 'LAST_7_DAYS',
    "Format": "TSV",
    "IncludeVAT": "YES",
    "IncludeDiscount": "NO"
    }
}