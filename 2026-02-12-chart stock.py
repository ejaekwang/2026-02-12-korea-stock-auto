import pandas as pd
from pykrx import stock
import datetime
import time
import schedule
import os

def save_stock_ranking():
    now = datetime.datetime.now()
    
    # 1. 바탕화면 경로 및 폴더 설정
    desktop_path = os.path.expanduser("~/Desktop")
    folder_path = os.path.join(desktop_path, "stock_data")
    
    if not os.path.exists(folder_path):
        os.makedirs(folder_path)

    print(f"[{now}] 주식 데이터 수집 시도 중...")
    
    try:
        today = now.strftime("%Y%m%d")
        
        # 주식 데이터 가져오기
        df = stock.get_market_price_change_by_ticker(today, today)
        
        # 장 시작 전이거나 휴장일이라 데이터가 없는 경우 처리
        if df.empty:
            print(f"[{now}] 수집할 데이터가 없습니다. (장 시작 전 또는 휴장일)")
            return

        # 등락률 상위 50개 정렬
        df_sorted = df.sort_values(by="등락률", ascending=False).head(20)
        
        # 파일명 설정 (예: 20260212_09시00분_순위.csv)
        filename = f"{folder_path}/{today}_{now.strftime('%H시%M분')}_순위.csv"
        df_sorted.to_csv(filename, encoding="utf-8-sig")
        
        print(f"✅ 바탕화면 저장 완료: {filename}")
        
    except Exception as e:
        print(f"❌ 에러 발생: {e}")

def shutdown_mac():
    print("📢 모든 데이터 수집 완료. 5분 후 아이맥을 종료합니다.")
    time.sleep(300) # 5분간 저장 시간 확보
    os.system("sudo shutdown -h now")

# --- 스케줄 설정 ---

# 1. 매일 09:00부터 15:00까지 1시간 간격 수집
for h in range(9, 16):
    schedule.every().day.at(f"{h:02d}:00").do(save_stock_ranking)

# 2. 장 마감 직전 15:30 수집
schedule.every().day.at("15:30").do(save_stock_ranking)

# 3. 15:35 아이맥 자동 종료
schedule.every().day.at("15:35").do(shutdown_mac)

# --- 프로그램 시작 ---
print("="*50)
print("🚀 프로그램이 시작되었습니다.")
print("📍 저장위치: 바탕화면/stock_data")
print("⏰ 수집시간: 09:00 ~ 15:30 (1시간 간격)")
print("💤 종료예정: 15:35")
print("="*50)

# 실행 즉시 한 번 테스트 (데이터가 있으면 저장, 없으면 메시지 출력)
save_stock_ranking()

while True:
    schedule.run_pending()
    time.sleep(60)