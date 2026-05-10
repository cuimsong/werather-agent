import os
import json
import httpx
from typing import Any
from datetime import datetime, timedelta
from dotenv import load_dotenv
from mcp.server.fastmcp import FastMCP

# 加载环境变量
load_dotenv()

# 初始化 MCP 服务器
mcp = FastMCP("WeatherServer")

# OpenWeather API 配置
OPENWEATHER_CURRENT_BASE = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_FORECAST_BASE = "https://api.openweathermap.org/data/2.5/forecast"
API_KEY = os.getenv("OPENWEATHER_API_KEY", "")
USER_AGENT = "weather-app/1.0"

async def fetch_current_weather(city: str) -> dict[str, Any] | None:
    """获取当前天气"""
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "zh_cn"
    }
    headers = {"User-Agent": USER_AGENT}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(OPENWEATHER_CURRENT_BASE, params=params, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"error": f"Request failed: {str(e)}"}

async def fetch_forecast(city: str, days: int = 5) -> dict[str, Any] | None:
    """获取未来天气预报（最多5天）"""
    params = {
        "q": city,
        "appid": API_KEY,
        "units": "metric",
        "lang": "zh_cn"
    }
    headers = {"User-Agent": USER_AGENT}

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(OPENWEATHER_FORECAST_BASE, params=params, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except httpx.HTTPStatusError as e:
            return {"error": f"HTTP error: {e.response.status_code}"}
        except Exception as e:
            return {"error": f"Request failed: {str(e)}"}

def format_current_weather(data: dict[str, Any] | str) -> str:
    """格式化当前天气（更详细）"""
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception as e:
            return f"Cannot parse weather data: {e}"

    if "error" in data:
        return f"⚠️ {data['error']}"

    city = data.get("name", "Unknown")
    country = data.get("sys", {}).get("country", "Unknown")
    
    # 获取基本天气信息
    main = data.get("main", {})
    temp = main.get("temp", "N/A")
    feels_like = main.get("feels_like", "N/A")
    temp_min = main.get("temp_min", "N/A")
    temp_max = main.get("temp_max", "N/A")
    pressure = main.get("pressure", "N/A")
    humidity = main.get("humidity", "N/A")
    
    # 获取天气描述
    weather_list = data.get("weather", [{}])
    description = weather_list[0].get("description", "Unknown")
    weather_icon = weather_list[0].get("main", "")
    
    # 获取风速
    wind = data.get("wind", {})
    wind_speed = wind.get("speed", "N/A")
    wind_deg = wind.get("deg", "N/A")
    wind_gust = wind.get("gust", "N/A")
    
    # 获取云量
    clouds = data.get("clouds", {})
    cloudiness = clouds.get("all", "N/A")
    
    # 能见度
    visibility = data.get("visibility", "N/A")
    
    # 获取日出日落时间
    sys = data.get("sys", {})
    sunrise = sys.get("sunrise")
    sunset = sys.get("sunset")
    
    # 格式化时间
    if sunrise:
        sunrise_time = datetime.fromtimestamp(sunrise).strftime("%H:%M")
    else:
        sunrise_time = "N/A"
    
    if sunset:
        sunset_time = datetime.fromtimestamp(sunset).strftime("%H:%M")
    else:
        sunset_time = "N/A"
    
    # 构建详细回复
    result = f"""🌤️ {city}, {country} - 当前天气

📍 位置: {city}, {country}

🌡️ 温度:
   • 当前: {temp}°C
   • 体感: {feels_like}°C
   • 最低: {temp_min}°C
   • 最高: {temp_max}°C

💧 湿度: {humidity}%

🌬️ 风速:
   • 风速: {wind_speed} m/s
   • 风向: {wind_deg}°
   • 阵风: {wind_gust} m/s

☁️ 云量: {cloudiness}%

👁️ 能见度: {visibility} m

🌅 日出: {sunrise_time}
🌇 日落: {sunset_time}

📋 天气描述: {description}
"""

    return result

def format_forecast(data: dict[str, Any] | str, days: int = 5) -> str:
    """格式化天气预报（更详细）"""
    if isinstance(data, str):
        try:
            data = json.loads(data)
        except Exception as e:
            return f"Cannot parse forecast data: {e}"

    if "error" in data:
        return f"⚠️ {data['error']}"

    city = data.get("city", {}).get("name", "Unknown")
    country = data.get("city", {}).get("country", "Unknown")

    result = f"""🌤️ {city}, {country} - 未来 {days} 天天气预报
{'='*50}
"""

    forecast_list = data.get("list", [])
    
    seen_dates = set()
    daily_forecasts = []

    # 获取每天中午12点的数据（最具代表性）
    for item in forecast_list:
        dt_txt = item.get("dt_txt", "")
        if not dt_txt:
            continue
        
        dt = datetime.strptime(dt_txt, "%Y-%m-%d %H:%M:%S")
        date_key = dt.date()
        
        # 每天只取一个数据点，优先取中午12点的
        hour = dt.hour
        
        if date_key not in seen_dates and len(seen_dates) < days:
            # 优先取中午12点，如果没有则取第一个
            if hour == 12 or len([d for d in forecast_list if datetime.strptime(d.get("dt_txt", ""), "%Y-%m-%d %H:%M:%S").date() == date_key]) == 0:
                seen_dates.add(date_key)
                
                # 获取详细数据
                main = item.get("main", {})
                temp = main.get("temp", "N/A")
                temp_min = main.get("temp_min", "N/A")
                temp_max = main.get("temp_max", "N/A")
                feels_like = main.get("feels_like", "N/A")
                pressure = main.get("pressure", "N/A")
                humidity = main.get("humidity", "N/A")
                
                weather_list = item.get("weather", [{}])
                description = weather_list[0].get("description", "Unknown")
                
                wind = item.get("wind", {})
                wind_speed = wind.get("speed", "N/A")
                wind_deg = wind.get("deg", "N/A")
                
                clouds = item.get("clouds", {})
                cloudiness = clouds.get("all", "N/A")
                
                # 格式化日期
                day_name = dt.strftime("%A")
                date_str = dt.strftime("%Y-%m-%d")
                
                # 详细天气信息
                forecast_text = f"""
📅 {day_name} ({date_str})
{'─'*30}
🌡️ 温度: {temp}°C (最高 {temp_max}°C, 最低 {temp_min}°C)
🥵 体感温度: {feels_like}°C
💧 湿度: {humidity}%
🌬️ 风速: {wind_speed} m/s
☁️ 云量: {cloudiness}%
🌤️ 天气: {description}
"""
                daily_forecasts.append(forecast_text)

    result += "\n".join(daily_forecasts)
    result += f"\n{'='*50}\n💡 提示: 以上数据基于每日中午12点的预报"
    
    return result

@mcp.tool()
async def query_weather(city: str) -> str:
    """
    Query current weather for a city with detailed information.
    :param city: City name (English, e.g., Beijing, Shanghai, Dezhou)
    :return: Detailed weather information
    """
    data = await fetch_current_weather(city)
    return format_current_weather(data)

@mcp.tool()
async def query_weather_forecast(city: str, days: int = 5) -> str:
    """
    Query weather forecast for a city with detailed information (up to 5 days).
    :param city: City name (English, e.g., Beijing, Shanghai, Dezhou)
    :param days: Number of days to forecast (1-5, default 5)
    :return: Detailed weather forecast
    """
    if days < 1:
        days = 1
    if days > 5:
        days = 5
    
    data = await fetch_forecast(city, days)
    return format_forecast(data, days)

@mcp.tool()
async def get_weather_tips(season: str) -> str:
    """Get weather tips and suggestions for a season"""
    tips = {
        "spring": """🌸 春季天气贴士:
• 多风，注意防风保暖
• 早晚温差大，建议携带外套
• 花粉较多，过敏者注意防护
• 适合户外活动，但要关注天气变化""",
        
        "summer": """☀️ 夏季天气贴士:
• 炎热，注意防暑降温
• 多喝水，补充水分
• 避免中午时段外出，防止晒伤
• 可能有雷阵雨，注意携带雨具""",
        
        "autumn": """🍁 秋季天气贴士:
• 干燥，注意补水
• 早晚温差大，建议穿衣叠穿
• 适合户外运动
• 注意天气变化，预防感冒""",
        
        "winter": """❄️ 冬季天气贴士:
• 寒冷，注意防寒保暖
• 室内外温差大，注意预防感冒
• 空气干燥，注意保湿
• 可能有雾霾，注意防护"""
    }
    
    return tips.get(season.lower(), """💡 通用天气贴士:
• 关注天气变化，及时调整着装
• 保持室内通风
• 适度运动，保持健康
• 遇到极端天气尽量减少外出""")

if __name__ == "__main__":
    mcp.run(transport='stdio')
