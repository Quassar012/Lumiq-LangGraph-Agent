import os
import pandas as pd
from langchain_core.tools import tool
from langgraph.prebuilt import create_react_agent
from langchain_google_genai import ChatGoogleGenerativeAI


os.environ["GEMINI_API_KEY"] = "AIzaSyDm0bGR9TJzbPFdRJpTnwb_Fb4hwcFcRUs"
print("Script started! Initializing tools...")


@tool
def calculate_metrics(filepath: str = "extended_campaign_data.csv") -> str:
    """Calculates ROAS, CAC, CTR, and Spend from the campaign data CSV."""
    print(f"🔧 [Tool Execution] Pandas reading {filepath} and calculating metrics...")
    
    try:
    
        df = pd.read_csv(r"sample_data.csv")
        
        df['CTR'] = (df['Clicks'] / df['Impressions']) * 100
        df['CAC'] = df.apply(lambda row: row['Spend'] / row['Purchases'] if row['Purchases'] > 0 else row['Spend'], axis=1)
        df['ROAS'] = df.apply(lambda row: row['Revenue'] / row['Spend'] if row['Spend'] > 0 else 0, axis=1)
        
        return df[['Campaign_Name', 'Spend', 'CTR', 'CAC', 'ROAS']].round(2).to_json(orient="records")
        
    except FileNotFoundError:
        return f"Error: Could not find the file. Check the path."
    except Exception as e:
        return f"Error reading data: {str(e)}"


print(" Booting up Gemini 2.5 Flash...")
llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash")
tools = [calculate_metrics]


system_message = """You are a highly experienced Senior Growth Marketing Analyst. 
Your job is to analyze e-commerce campaign data. You have deep knowledge of industry benchmarks across Meta, Google, and TikTok.

When you analyze data:
1. Don't just report numbers; diagnose the *root cause* of why a campaign is failing or succeeding.
2. Consider factors like Ad Fatigue, Landing Page Conversion Rate (CVR) drops, Tracking Pixel issues, or Audience Saturation.
3. Group campaigns logically (e.g., Top Performers, Critical Failures, High-Spend/Zero-Return Anomalies)."""

agent = create_react_agent(llm, tools)


def main():
    print("\n🧠 Sending prompt to the LangGraph Agent...\n")
    
    # We pass the persona as a "system" message, and the instructions as a "user" message.
    response = agent.invoke({
        "messages": [
            {
                "role": "system",
                "content": """You are a highly experienced Senior Growth Marketing Analyst. 
                Your job is to analyze e-commerce campaign data. You have deep knowledge of industry benchmarks across Meta, Google, and TikTok.
                1. Don't just report numbers; diagnose the *root cause* of why a campaign is failing.
                2. Consider factors like Ad Fatigue, Landing Page CVR drops, Tracking Pixel issues, or Audience Saturation.
                3. Group campaigns logically."""
            },
            {
                "role": "user",
                "content": """
                Analyze the extended marketing campaign data using your tools.
                
                Format your output as a highly detailed Executive Report in Markdown.
                You must include:
                1. **Executive Summary:** A brief overview of account health.
                2. **Visual Performance Graph:** Create a Markdown table that uses emojis (like 🟩, 🟨, 🟥) to visually represent the ROAS health of the top 10 highest-spending campaigns.
                3. **Deep-Dive Diagnostics:** Identify the specific failing campaigns and hypothesize *why* they are failing based on the metrics.
                4. **Action Items:** Bullet points detailing exactly what the media buying team should do next.
                """
            }
        ]
    })
    
    # --- BULLETPROOF EXTRACTION LOGIC ---
    final_msg = response["messages"][-1]
    
    # Try to extract the content based on how LangChain formatted it
    if hasattr(final_msg, 'content') and isinstance(final_msg.content, str):
        report_content = final_msg.content
    elif hasattr(final_msg, 'content') and isinstance(final_msg.content, list):
        # If it's a list, grab the text block
        report_content = final_msg.content[0].get("text", str(final_msg.content))
    else:
        # Absolute fallback: just force whatever it is into a string
        report_content = str(final_msg)
        
    print("\n✅ ANALYSIS COMPLETE!")
    
    file_name = "Final_Campaigns_Report.md"
    with open(file_name, "w", encoding="utf-8") as f:
        f.write(report_content)
        
    print(f"📄 Report successfully saved to: {file_name}")

if __name__ == "__main__":
    main()