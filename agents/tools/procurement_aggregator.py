import mysql.connector
import pandas as pd
from datetime import datetime

class ProcurementAgent:
    def __init__(self):
        # Database connection - ensure these match your MySQL setup
        self.db_config = {
            "host": "localhost",
            "user": "root",
            "password": "yourpassword",
            "database": "fpo_db"
        }

    def aggregate_active_demands(self):
        """Queries the DB to sum up all pending input requirements."""
        try:
            conn = mysql.connector.connect(**self.db_config)

            # This query joins your Farmer interactions with the demand data
            # We filter for 'COMPLETED_TRANSACTION' status set by your Coordinator
            query = """
                    SELECT
                        crop_type,
                        SUM(planned_area_acres) as total_acres,
                        COUNT(farmer_id) as total_farmers
                    FROM farmer_interactions
                    WHERE status = 'COMPLETED_TRANSACTION'
                      AND created_at >= DATE_SUB(NOW(), INTERVAL 30 DAY)
                    GROUP BY crop_type; \
                    """

            df = pd.read_sql(query, conn)
            conn.close()
            return df
        except Exception as e:
            print(f"Aggregation Error: {e}")
            return None

    def generate_procurement_report(self, df):
        """Converts raw acres into a professional bulk-order summary."""
        if df is None or df.empty:
            return "❌ No pending demands found for aggregation."

        report = f"🏢 *FPO BULK PROCUREMENT REPORT*\n📅 *Generated:* {datetime.now().strftime('%Y-%m-%d')}\n"
        report += "➖➖➖➖➖➖➖➖➖➖➖➖\n"

        for _, row in df.iterrows():
            # Apply your Rule-Based logic (Example: 50kg Urea per acre)
            total_urea = row['total_acres'] * 50
            total_dap = row['total_acres'] * 30

            report += f"🌾 *Crop:* {row['crop_type']}\n"
            report += f"👥 *Farmers:* {row['total_farmers']}\n"
            report += f"📏 *Total Area:* {row['total_acres']} Acres\n"
            report += f"📦 *Urea Required:* {total_urea} kg\n"
            report += f"📦 *DAP Required:* {total_dap} kg\n"
            report += "➖➖➖➖➖➖➖➖➖➖➖➖\n"

        return report

# Quick Test
if __name__ == "__main__":
    agent = ProcurementAgent()
    data = agent.aggregate_active_demands()
    print(agent.generate_procurement_report(data))