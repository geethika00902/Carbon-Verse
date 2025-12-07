from streamlit.components.v1 import html
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import matplotlib.pyplot as plt
import io
import pandas as pd
def click_element(element):
    open_script = f"<script type = 'text/javascript'>window.parent.document.querySelector('[id^=tabs-bui][id$=-{element}]').click();</script>"
    html(open_script, width=0, height=0)


sample = {'Body Type': 2,
 'Sex': 0,
 'How Often Shower': 1,
 'Social Activity': 2,
 'Monthly Grocery Bill': 230,
 'Frequency of Traveling by Air': 2,
 'Vehicle Monthly Distance Km': 210,
 'Waste Bag Size': 2,
 'Waste Bag Weekly Count': 4,
 'How Long TV PC Daily Hour': 7,
 'How Many New Clothes Monthly': 26,
 'How Long Internet Daily Hour': 1,
 'Energy efficiency': 0,
 'Do You Recyle_Paper': 0,
 'Do You Recyle_Plastic': 0,
 'Do You Recyle_Glass': 0,
 'Do You Recyle_Metal': 1,
 'Cooking_with_stove': 1,
 'Cooking_with_oven': 1,
 'Cooking_with_microwave': 0,
 'Cooking_with_grill': 0,
 'Cooking_with_airfryer': 1,
 'Diet_omnivore': 0,
 'Diet_pescatarian': 1,
 'Diet_vegan': 0,
 'Diet_vegetarian': 0,
 'Heating Energy Source_coal': 1,
 'Heating Energy Source_electricity': 0,
 'Heating Energy Source_natural gas': 0,
 'Heating Energy Source_wood': 0,
 'Transport_private': 0,
 'Transport_public': 1,
 'Transport_walk/bicycle': 0,
 'Vehicle Type_None': 1,
 'Vehicle Type_diesel': 0,
 'Vehicle Type_electric': 0,
 'Vehicle Type_hybrid': 0,
 'Vehicle Type_lpg': 0,
 'Vehicle Type_petrol': 0}

def input_preprocessing(data):
    data["Body Type"] = data["Body Type"].map({'underweight':0, 'normal':1, 'overweight':2, 'obese':3})
    data["Sex"] = data["Sex"].map({'female':0, 'male':1})
    data = pd.get_dummies(data, columns=["Diet","Heating Energy Source","Transport","Vehicle Type"], dtype=int)
    data["How Often Shower"] = data["How Often Shower"].map({'less frequently':0, 'daily':1, "twice a day":2, "more frequently":3})
    data["Social Activity"] = data["Social Activity"].map({'never':0, 'sometimes':1, "often":2})
    data["Frequency of Traveling by Air"] = data["Frequency of Traveling by Air"].map({'never':0, 'rarely':1, "frequently":2, "very frequently":3})
    data["Waste Bag Size"] = data["Waste Bag Size"].map({'small':0, 'medium':1, "large":2,  "extra large":3})
    data["Energy efficiency"] = data["Energy efficiency"].map({'No':0, 'Sometimes':1, "Yes":2})
    return data
def hesapla(model,ss, sample_df):
    copy_df = sample_df.copy()
    travels = copy_df[["Frequency of Traveling by Air",
                         "Vehicle Monthly Distance Km",
                         'Transport_private',
                          'Transport_public',
                          'Transport_walk/bicycle',
                          'Vehicle Type_None',
                          'Vehicle Type_diesel',
                          'Vehicle Type_electric',
                          'Vehicle Type_hybrid',
                          'Vehicle Type_lpg',
                          'Vehicle Type_petrol']]
    copy_df[list(set(copy_df.columns) - set(travels.columns))] = 0
    travel = np.exp(model.predict(ss.transform(copy_df)))

    copy_df = sample_df.copy()
    energys = copy_df[[ 'Heating Energy Source_coal','How Often Shower', 'How Long TV PC Daily Hour',
                         'Heating Energy Source_electricity','How Long Internet Daily Hour',
                         'Heating Energy Source_natural gas',
                         'Cooking_with_stove',
                          'Cooking_with_oven',
                          'Cooking_with_microwave',
                          'Cooking_with_grill',
                          'Cooking_with_airfryer',
                         'Heating Energy Source_wood','Energy efficiency']]
    copy_df[list(set(copy_df.columns) - set(energys.columns))] = 0
    energy = np.exp(model.predict(ss.transform(copy_df)))

    copy_df = sample_df.copy()
    wastes = copy_df[[  'Do You Recyle_Paper','How Many New Clothes Monthly',
                         'Waste Bag Size',
                         'Waste Bag Weekly Count',
                         'Do You Recyle_Plastic',
                         'Do You Recyle_Glass',
                         'Do You Recyle_Metal',
                         'Social Activity',]]
    copy_df[list(set(copy_df.columns) - set(wastes.columns))] = 0
    waste = np.exp(model.predict(ss.transform(copy_df)))

    copy_df = sample_df.copy()
    diets = copy_df[[ 'Diet_omnivore',
                     'Diet_pescatarian',
                     'Diet_vegan',
                     'Diet_vegetarian', 'Monthly Grocery Bill','Transport_private',
                     'Transport_public',
                     'Transport_walk/bicycle',
                      'Heating Energy Source_coal',
                      'Heating Energy Source_electricity',
                      'Heating Energy Source_natural gas',
                      'Heating Energy Source_wood',
                      ]]
    copy_df[list(set(copy_df.columns) - set(diets.columns))] = 0
    diet = np.exp(model.predict(ss.transform(copy_df)))
    hesap = {"Travel": travel[0], "Energy": energy[0], "Waste": waste[0], "Diet": diet[0]}

    return hesap


def get_co2_status(prediction):
    """Determine CO2 emission status based on prediction value"""
    if prediction < 500:
        return "Low", "#4CAF50", "🟢", "Your carbon footprint is relatively low. Great job!"
    elif prediction < 1000:
        return "Medium", "#FF9800", "🟡", "Your carbon footprint is moderate. There's room for improvement."
    else:
        return "High", "#F44336", "🔴", "Your carbon footprint is high. Consider reducing your emissions."

def get_suggestions(breakdown):
    """Get suggestions for reducing emissions based on category breakdown"""
    suggestions = []
    
    # Always show suggestions for all categories
    # Travel suggestions
    suggestions.append({
        "category": "🚗 Travel",
        "value": round(breakdown["Travel"]),
        "tips": [
            "Use public transportation or carpool instead of driving alone",
            "Consider walking or cycling for short distances",
            "Reduce air travel frequency - combine trips when possible",
            "Switch to electric or hybrid vehicles if available",
            "Plan routes efficiently to reduce total distance traveled",
            "Maintain your vehicle properly for better fuel efficiency"
        ]
    })
    
    # Energy suggestions
    suggestions.append({
        "category": "⚡ Energy",
        "value": round(breakdown["Energy"]),
        "tips": [
            "Switch to renewable energy sources (solar, wind)",
            "Use energy-efficient appliances and LED bulbs",
            "Reduce heating/cooling by adjusting thermostat by 1-2°C",
            "Unplug electronics when not in use",
            "Take shorter showers and use cold water when possible",
            "Use energy-efficient cooking methods (microwave, air fryer)",
            "Insulate your home to reduce heating/cooling needs"
        ]
    })
    
    # Waste suggestions
    suggestions.append({
        "category": "🗑️ Waste",
        "value": round(breakdown["Waste"]),
        "tips": [
            "Recycle paper, plastic, glass, and metal materials",
            "Reduce food waste by meal planning and proper storage",
            "Buy products with less packaging",
            "Compost organic waste",
            "Buy fewer new clothes - consider second-hand shopping",
            "Use reusable bags, bottles, and containers",
            "Repair items instead of replacing them"
        ]
    })
    
    # Diet suggestions
    suggestions.append({
        "category": "🍽️ Diet",
        "value": round(breakdown["Diet"]),
        "tips": [
            "Reduce meat consumption - try plant-based meals",
            "Buy local and seasonal produce",
            "Reduce food waste by planning meals",
            "Choose organic and sustainably sourced foods",
            "Eat less processed foods",
            "Consider vegetarian or vegan options more often",
            "Grow your own vegetables if possible"
        ]
    })
    
    # Sort by value (highest first)
    suggestions.sort(key=lambda x: x["value"], reverse=True)
    
    return suggestions

def create_bar_chart_image(breakdown):
    """Create a bar chart image showing category breakdown"""
    categories = list(breakdown.keys())
    values = [round(val) for val in breakdown.values()]
    colors = ["#29ad9f", "#1dc8b8", "#99d9d9", "#b4e3dd"]
    
    plt.figure(figsize=(10, 6))
    bars = plt.bar(categories, values, color=colors, edgecolor='white', linewidth=2)
    plt.ylabel('kgCO₂e', fontsize=16, fontweight='bold')
    plt.xlabel('Category', fontsize=16, fontweight='bold')
    plt.title('Carbon Footprint by Category', fontsize=20, fontweight='bold', pad=20)
    plt.xticks(fontsize=14)
    plt.yticks(fontsize=12)
    plt.grid(axis='y', alpha=0.3, linestyle='--')
    
    # Add value labels on bars
    for bar, value in zip(bars, values):
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2., height,
                f'{value:.0f} kgCO₂e',
                ha='center', va='bottom', fontsize=12, fontweight='bold')
    
    plt.tight_layout()
    
    # Save to bytes
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png', dpi=100, bbox_inches='tight', facecolor='white')
    img_buffer.seek(0)
    plt.close()
    
    return img_buffer

def create_dashboard_html(prediction, breakdown):
    """Create HTML dashboard showing CO2 status with bar chart and suggestions"""
    status, color, icon, message = get_co2_status(prediction)
    
    # Calculate percentage for progress bar (assuming max is 2000 kgCO2e)
    max_co2 = 2000
    percentage = min((prediction / max_co2) * 100, 100)
    
    # Get suggestions
    suggestions = get_suggestions(breakdown)
    
    # Create suggestions HTML
    suggestions_html = ""
    for sug in suggestions:
        tips_html = "".join([f'<li style="margin-bottom: 10px; font-size: 18px;">{tip}</li>' for tip in sug["tips"]])
        category_color = "#F44336" if sug["value"] > 300 else "#FF9800" if sug["value"] > 150 else "#4CAF50"
        suggestions_html += f"""
<div style="background: #f9f9f9; padding: 20px; border-radius: 15px; margin-bottom: 20px; border-left: 5px solid {category_color};">
<h3 style="color: {category_color}; font-size: 24px; margin-bottom: 10px; margin-top: 0;">{sug["category"]} - {sug["value"]} kgCO₂e</h3>
<p style="font-size: 18px; color: #666; margin-bottom: 15px; margin-top: 0;">Here's how you can reduce your {sug["category"].split(" ")[1]} emissions:</p>
<ul style="margin: 0; padding-left: 25px; color: #333;">
{tips_html}
</ul>
</div>
"""
    
    dashboard_html = f"""<div style="background: rgba(255, 255, 255, 0.95); padding: 30px; border-radius: 20px; margin: 20px 0; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);">
<div style="text-align: center; margin-bottom: 25px;">
<h2 style="color: #039e8e; font-size: 32px; margin-bottom: 15px;">📊 Carbon Footprint Dashboard</h2>
</div>
<div style="display: flex; justify-content: center; align-items: center; margin-bottom: 30px;">
<div style="background: {color}; color: white; padding: 25px 40px; border-radius: 15px; text-align: center; min-width: 250px;">
<div style="font-size: 48px; margin-bottom: 10px;">{icon}</div>
<div style="font-size: 36px; font-weight: bold; margin-bottom: 5px;">{status}</div>
<div style="font-size: 24px; opacity: 0.9;">CO₂ Level</div>
</div>
</div>
<div style="margin-bottom: 25px;">
<div style="display: flex; justify-content: space-between; margin-bottom: 10px;">
<span style="font-size: 22px; font-weight: bold; color: #333;">Monthly Emission</span>
<span style="font-size: 22px; font-weight: bold; color: {color};">{prediction:.0f} kgCO₂e</span>
</div>
<div style="background: #e0e0e0; height: 30px; border-radius: 15px; overflow: hidden; position: relative;">
<div style="background: {color}; height: 100%; width: {percentage}%; transition: width 0.5s ease; border-radius: 15px;"></div>
</div>
<div style="display: flex; justify-content: space-between; margin-top: 5px; font-size: 16px; color: #666;">
<span>0</span>
<span>2000 kgCO₂e</span>
</div>
</div>
<div style="background: #f5f5f5; padding: 20px; border-radius: 15px; border-left: 5px solid {color}; margin-bottom: 30px;">
<p style="font-size: 22px; color: #333; margin: 0; line-height: 1.6;">{message}</p>
</div>
<div style="margin-top: 30px; margin-bottom: 30px;">
<h3 style="color: #039e8e; font-size: 28px; margin-bottom: 20px; text-align: center;">📊 Emission Breakdown by Category</h3>
<div id="bar-chart-container" style="text-align: center; margin: 20px 0;">
<!-- Bar chart will be inserted here -->
</div>
</div>
<div style="margin-top: 40px;">
<h3 style="color: #039e8e; font-size: 28px; margin-bottom: 25px; text-align: center;">💡 Suggestions to Reduce Your Carbon Footprint</h3>
{suggestions_html}
</div>
</div>"""
    return dashboard_html

def chart(model, scaler,sample_df, prediction):
    p = hesapla(model, scaler,sample_df)
    bbox_props = dict(boxstyle="round", facecolor="white", edgecolor="white", alpha=0.7)

    plt.figure(figsize=(10, 10))
    patches, texts = plt.pie(x=p.values(),
                             labels=p.keys(),
                             explode=[0.03] * 4,
                             labeldistance=0.75,
                             colors=["#29ad9f", "#1dc8b8", "#99d9d9", "#b4e3dd" ], shadow=True,
                             textprops={'fontsize': 20, 'weight': 'bold', "color": "#000000ad"})
    for text in texts:
        text.set_horizontalalignment('center')

    data = io.BytesIO()
    plt.savefig(data, transparent=True)

    background = Image.open("./media/default.png")
    draw = ImageDraw.Draw(background)
    font1 = ImageFont.truetype(font="./style/ArchivoBlack-Regular.ttf", size=50)
    font = ImageFont.truetype(font="./style/arialuni.ttf", size=50)
    draw.text(xy=(320, 50), text=f"  How big is your\nCarbon Footprint?", font=font1, fill="#039e8e", stroke_width=1, stroke_fill="#039e8e")
    draw.text(xy=(370, 250), text=f"Monthly Emission \n\n   {prediction:.0f} kgCO₂e", font=font, fill="#039e8e", stroke_width=1, stroke_fill="#039e8e")
    data_back = io.BytesIO()
    background.save(data_back, "PNG")
    background = Image.open(data_back).convert('RGBA')
    piechart = Image.open(data)
    ayak = Image.open("./media/ayak.png").resize((370, 370))
    bg_width, bg_height = piechart.size
    ov_width, ov_height = ayak.size
    x = (bg_width - ov_width) // 2
    y = (bg_height - ov_height) // 2
    piechart.paste(ayak, (x, y), ayak.convert('RGBA'))
    background.paste(piechart, (40, 200), piechart.convert('RGBA'))
    data2 = io.BytesIO()
    background.save(data2, "PNG")
    background = Image.open(data2).resize((700, 700))
    data3 = io.BytesIO()
    background.save(data3, "PNG")
    return data3




