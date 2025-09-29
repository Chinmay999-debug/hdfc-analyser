import re
import logging

logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")


def extract_hdfc_summary(text):
    """
    Extract summary values from HDFC statement text.
    Looks for a line with 6 numeric values:
    Opening Balance | Dr Count | Cr Count | Debits | Credits | Closing Balance
    """
    # Regex for 6 numeric values (allowing commas, decimals, negatives)
    pattern = re.compile(r"([\d,]+\.\d+)\s+(\d+)\s+(\d+)\s+([\d,]+\.\d+)\s+([\d,]+\.\d+)\s+([\d,]+\.\d+)")
    
    matches = pattern.findall(text)
    if not matches:
        logging.error("❌ No summary match found in this PDF")
        return None

    # Use the last summary line (sometimes multiple appear in merged PDFs)
    opening, dr_count, cr_count, debits, credits, closing = matches[-1]

    try:
        return {
            "opening_balance": float(opening.replace(",", "")),
            "dr_count": int(dr_count),
            "cr_count": int(cr_count),
            "total_debits": float(debits.replace(",", "")),
            "total_credits": float(credits.replace(",", "")),
            "closing_balance": float(closing.replace(",", "")),
        }
    except Exception as e:
        logging.error(f"❌ Error parsing summary numbers: {e}")
        return None


def combine_summaries(summaries):
    """
    Combine multiple summaries into one final summary.
    Opening balance = from first file
    Closing balance = from last file
    Others = summed
    """
    if not summaries:
        return None

    combined = {
        "opening_balance": summaries[0]["opening_balance"],
        "closing_balance": summaries[-1]["closing_balance"],
        "dr_count": sum(s["dr_count"] for s in summaries),
        "cr_count": sum(s["cr_count"] for s in summaries),
        "total_debits": sum(s["total_debits"] for s in summaries),
        "total_credits": sum(s["total_credits"] for s in summaries),
    }

    # ABB = (Opening + Closing) / 2
    combined["average_balance"] = (combined["opening_balance"] + combined["closing_balance"]) / 2
    return combined
