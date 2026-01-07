# markowitz.py
"""
Markowitz Portfolio Recommendation Engine
Digunakan oleh aplikasi SiCuan
"""

# Dataset aset (simulasi realistis)
ASSETS = {
    "Saham Blue Chip": {
        "expected_return": 0.12,
        "risk": 0.20
    },
    "Saham Growth": {
        "expected_return": 0.18,
        "risk": 0.30
    },
    "Obligasi": {
        "expected_return": 0.06,
        "risk": 0.05
    }
}

# Mapping profil risiko -> hasil optimasi Markowitz
RISK_PROFILE_MAP = {
    "Konservatif": {
        "description": "Fokus menjaga nilai dengan risiko rendah",
        "allocation": {
            "Obligasi": 0.70,
            "Saham Blue Chip": 0.30
        }
    },
    "Moderat": {
        "description": "Keseimbangan antara pertumbuhan dan keamanan",
        "allocation": {
            "Saham Blue Chip": 0.50,
            "Obligasi": 0.30,
            "Saham Growth": 0.20
        }
    },
    "Agresif": {
        "description": "Fokus pertumbuhan jangka panjang dengan risiko tinggi",
        "allocation": {
            "Saham Growth": 0.60,
            "Saham Blue Chip": 0.30,
            "Obligasi": 0.10
        }
    }
}

def generate_markowitz_recommendation(profil_risiko, total_dana):
    """
    Menghasilkan rekomendasi portofolio berdasarkan teori Markowitz
    """

    profile = RISK_PROFILE_MAP.get(profil_risiko)
    if not profile:
        return None

    allocation_result = []
    total_expected_return = 0

    for asset, weight in profile["allocation"].items():
        asset_data = ASSETS[asset]

        amount = total_dana * weight
        expected_gain = amount * asset_data["expected_return"]

        total_expected_return += expected_gain

        allocation_result.append({
            "asset": asset,
            "percentage": int(weight * 100),
            "amount": round(amount),
            "expected_return": round(expected_gain)
        })

    return {
        "profil": profil_risiko,
        "description": profile["description"],
        "allocation": allocation_result,
        "expected_gain": round(total_expected_return),
        "expected_value_1year": round(total_dana + total_expected_return)
    }
