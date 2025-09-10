#!/usr/bin/env python3
"""
HTML을 PDF로 변환하는 간단한 스크립트
"""

import os
import sys
import subprocess
from pathlib import Path

def convert_html_to_pdf_with_chrome(html_file, pdf_file=None):
    """Chrome의 헤드리스 모드를 사용하여 HTML을 PDF로 변환"""
    if not pdf_file:
        pdf_file = html_file.replace('.html', '.pdf')
    
    # Chrome 경로 찾기 (macOS)
    chrome_paths = [
        '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
        '/Applications/Chromium.app/Contents/MacOS/Chromium',
        'google-chrome',
        'chromium-browser',
        'chrome'
    ]
    
    chrome_path = None
    for path in chrome_paths:
        if os.path.exists(path) or subprocess.run(['which', path.split('/')[-1]], capture_output=True).returncode == 0:
            chrome_path = path
            break
    
    if not chrome_path:
        print("❌ Chrome 또는 Chromium을 찾을 수 없습니다.")
        return False
    
    try:
        # HTML 파일의 절대 경로
        html_path = os.path.abspath(html_file)
        pdf_path = os.path.abspath(pdf_file)
        
        # Chrome 헤드리스 모드로 PDF 생성
        cmd = [
            chrome_path,
            '--headless',
            '--disable-gpu',
            '--print-to-pdf=' + pdf_path,
            '--print-to-pdf-no-header',
            'file://' + html_path
        ]
        
        print(f"📄 PDF 변환 중: {html_file} → {pdf_file}")
        result = subprocess.run(cmd, capture_output=True, text=True)
        
        if result.returncode == 0 and os.path.exists(pdf_file):
            print(f"✅ PDF 변환 완료: {pdf_file}")
            print(f"📁 PDF 파일 경로: {pdf_path}")
            return True
        else:
            print(f"❌ PDF 변환 실패: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False

def convert_with_system_print(html_file, pdf_file=None):
    """시스템의 인쇄 기능을 사용하여 PDF 변환 (macOS AppleScript)"""
    if not pdf_file:
        pdf_file = html_file.replace('.html', '.pdf')
    
    try:
        html_path = os.path.abspath(html_file)
        pdf_path = os.path.abspath(pdf_file)
        
        # AppleScript를 사용하여 Safari에서 PDF로 저장
        applescript = f'''
        tell application "Safari"
            activate
            open location "file://{html_path}"
            delay 3
            tell application "System Events"
                keystroke "p" using command down
                delay 2
                click button "PDF" of sheet 1 of window 1 of application process "Safari"
                delay 1
                click menu item "Save as PDF..." of menu 1 of button "PDF" of sheet 1 of window 1 of application process "Safari"
                delay 2
                keystroke "{pdf_path}"
                delay 1
                keystroke return
                delay 2
            end tell
            close front window
        end tell
        '''
        
        print(f"📄 PDF 변환 중 (Safari 사용): {html_file} → {pdf_file}")
        result = subprocess.run(['osascript', '-e', applescript], capture_output=True, text=True)
        
        if os.path.exists(pdf_file):
            print(f"✅ PDF 변환 완료: {pdf_file}")
            return True
        else:
            print("❌ PDF 변환에 실패했습니다.")
            return False
            
    except Exception as e:
        print(f"❌ 오류 발생: {e}")
        return False

def main():
    if len(sys.argv) < 2:
        print("사용법: python html_to_pdf.py <html_file> [pdf_file]")
        sys.exit(1)
    
    html_file = sys.argv[1]
    pdf_file = sys.argv[2] if len(sys.argv) > 2 else None
    
    if not os.path.exists(html_file):
        print(f"❌ HTML 파일을 찾을 수 없습니다: {html_file}")
        sys.exit(1)
    
    print("🔄 PDF 변환 시도 중...")
    
    # Chrome 헤드리스 모드 시도
    if convert_html_to_pdf_with_chrome(html_file, pdf_file):
        return
    
    print("Chrome을 사용할 수 없습니다. 수동 변환 안내를 제공합니다.")
    print("\n💡 수동 PDF 변환 방법:")
    print("1. HTML 파일을 브라우저에서 열기")
    print("2. Cmd + P (인쇄)")
    print("3. '대상' 드롭다운에서 'PDF로 저장' 선택")
    print("4. 파일명 입력 후 저장")

if __name__ == "__main__":
    main()
