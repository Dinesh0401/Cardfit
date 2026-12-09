"""Code-owned issuer evidence URLs for the five conditional calculators."""
ICICI_URL = "https://www.icici.bank.in/personal-banking/cards/credit-card/amazon-pay-credit-card/faqs"
SBI_NOTICE = "https://www.sbicard.com/sbi-card-en/assets/docs/pdf/cashback-revised.pdf"
SBI_FEES = "https://www.sbicard.com/en/most-important-terms-and-conditions.page"
ACE_URL = "https://www.axis.bank.in/cards/credit-card/axis-bank-ace-credit-card"
FLIPKART_URL = "https://www.axis.bank.in/cards/credit-card/flipkart-axisbank-credit-card"
AXIS_CASHBACK_URL = "https://www.axis.bank.in/cards/credit-card/cashback-credit-card"

DOCUMENTS = (
    ("amazon-pay-icici", "icici-faq", ICICI_URL, "text/html"),
    ("cashback-sbi", "sbi-revision", SBI_NOTICE, "application/pdf"),
    ("cashback-sbi", "sbi-fees", SBI_FEES, "text/html"),
    ("axis-ace", "axis-ace", ACE_URL, "text/html"),
    ("axis-flipkart", "axis-flipkart", FLIPKART_URL, "text/html"),
    ("axis-cashback", "axis-cashback", AXIS_CASHBACK_URL, "text/html"),
)
