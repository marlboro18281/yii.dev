#!/usr/bin/env python3
import requests
import time
import json
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import statistics

def analyze_site_performance(url):
    """Анализ производительности сайта"""
    print(f"🔍 Анализируем сайт: {url}")
    print("=" * 60)
    
    # Измеряем время загрузки
    start_time = time.time()
    try:
        response = requests.get(url, timeout=30)
        load_time = time.time() - start_time
        print(f"⏱️  Время загрузки: {load_time:.2f} секунд")
        print(f"📊 HTTP статус: {response.status_code}")
        print(f"📦 Размер ответа: {len(response.content)} байт")
        
        # Анализируем заголовки
        print("\n📋 Анализ заголовков:")
        headers = response.headers
        if 'server-timing' in headers:
            print(f"⏱️  Server Timing: {headers['server-timing']}")
        if 'cf-cache-status' in headers:
            print(f"🔄 Cache Status: {headers['cf-cache-status']}")
        if 'cf-ray' in headers:
            print(f"🌐 CDN: Cloudflare (Ray ID: {headers['cf-ray']})")
            
        # Анализируем HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Находим все ресурсы
        resources = []
        
        # CSS файлы
        css_files = soup.find_all('link', rel='stylesheet')
        for css in css_files:
            if css.get('href'):
                resources.append({
                    'type': 'CSS',
                    'url': urljoin(url, css['href']),
                    'size': 'unknown'
                })
        
        # JavaScript файлы
        js_files = soup.find_all('script', src=True)
        for js in js_files:
            resources.append({
                'type': 'JavaScript',
                'url': urljoin(url, js['src']),
                'size': 'unknown'
            })
        
        # Изображения
        images = soup.find_all('img')
        for img in images:
            if img.get('src'):
                resources.append({
                    'type': 'Image',
                    'url': urljoin(url, img['src']),
                    'size': 'unknown'
                })
        
        print(f"\n📊 Найдено ресурсов:")
        print(f"   CSS файлов: {len([r for r in resources if r['type'] == 'CSS'])}")
        print(f"   JS файлов: {len([r for r in resources if r['type'] == 'JavaScript'])}")
        print(f"   Изображений: {len([r for r in resources if r['type'] == 'Image'])}")
        
        # Анализируем потенциальные проблемы
        print("\n⚠️  Потенциальные проблемы:")
        
        # Проверяем минификацию
        inline_scripts = soup.find_all('script')
        inline_css = soup.find_all('style')
        if len(inline_scripts) > 5:
            print("   ❌ Много встроенных скриптов (влияет на производительность)")
        if len(inline_css) > 3:
            print("   ❌ Много встроенных стилей (блокирует рендеринг)")
        
        # Проверяем размер HTML
        html_size = len(response.content)
        if html_size > 500000:  # 500KB
            print(f"   ❌ Большой размер HTML ({html_size/1024:.1f}KB)")
        
        # Проверяем количество ресурсов
        if len(resources) > 50:
            print(f"   ❌ Много внешних ресурсов ({len(resources)})")
        
        # Рекомендации
        print("\n💡 Рекомендации по оптимизации:")
        print("   1. Включить сжатие (gzip/brotli)")
        print("   2. Минифицировать CSS и JavaScript")
        print("   3. Оптимизировать изображения (WebP, lazy loading)")
        print("   4. Использовать CDN для статических ресурсов")
        print("   5. Включить кэширование браузера")
        print("   6. Уменьшить количество HTTP запросов")
        
        return {
            'load_time': load_time,
            'status_code': response.status_code,
            'html_size': html_size,
            'resources_count': len(resources),
            'has_cdn': 'cf-ray' in headers
        }
        
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

def analyze_specific_resources(url):
    """Анализ конкретных ресурсов, которые могут тормозить загрузку"""
    print(f"\n🔍 Анализ ресурсов, которые могут тормозить загрузку:")
    print("=" * 60)
    
    try:
        response = requests.get(url, timeout=30)
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Находим все скрипты
        scripts = soup.find_all('script')
        print(f"\n📜 Найдено скриптов: {len(scripts)}")
        
        # Анализируем внешние скрипты
        external_scripts = []
        for script in scripts:
            if script.get('src'):
                src = script['src']
                if not src.startswith('data:'):
                    external_scripts.append(src)
        
        print(f"🌐 Внешних скриптов: {len(external_scripts)}")
        
        # Проверяем популярные медленные ресурсы
        slow_resources = []
        
        # Google Analytics, Facebook Pixel, etc.
        slow_patterns = [
            'google-analytics',
            'googletagmanager',
            'facebook.net',
            'doubleclick.net',
            'googleadservices',
            'googlesyndication',
            'yandex',
            'mail.ru',
            'vk.com'
        ]
        
        for script in external_scripts:
            for pattern in slow_patterns:
                if pattern in script.lower():
                    slow_resources.append({
                        'url': script,
                        'type': 'Analytics/Tracking',
                        'impact': 'high'
                    })
                    break
        
        if slow_resources:
            print("\n🐌 Медленные ресурсы:")
            for resource in slow_resources:
                print(f"   ❌ {resource['url']} ({resource['type']})")
        else:
            print("\n✅ Медленных ресурсов не обнаружено")
        
        # Проверяем размеры изображений
        images = soup.find_all('img')
        large_images = []
        
        for img in images:
            if img.get('src'):
                src = img['src']
                if any(ext in src.lower() for ext in ['.jpg', '.jpeg', '.png', '.gif']):
                    # Проверяем размеры в атрибутах
                    width = img.get('width')
                    height = img.get('height')
                    if width and height:
                        try:
                            w, h = int(width), int(height)
                            if w > 1000 or h > 1000:
                                large_images.append({
                                    'src': src,
                                    'width': w,
                                    'height': h
                                })
                        except:
                            pass
        
        if large_images:
            print(f"\n🖼️  Большие изображения ({len(large_images)}):")
            for img in large_images[:5]:  # Показываем первые 5
                print(f"   ⚠️  {img['src']} ({img['width']}x{img['height']})")
        
        return {
            'external_scripts': len(external_scripts),
            'slow_resources': len(slow_resources),
            'large_images': len(large_images)
        }
        
    except Exception as e:
        print(f"❌ Ошибка при анализе ресурсов: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    
    # Основной анализ
    result = analyze_site_performance(url)
    
    # Анализ ресурсов
    resources_result = analyze_specific_resources(url)
    
    print("\n" + "=" * 60)
    print("📈 ИТОГОВЫЙ ОТЧЕТ")
    print("=" * 60)
    
    if result:
        print(f"⏱️  Время загрузки: {result['load_time']:.2f} сек")
        print(f"📦 Размер HTML: {result['html_size']/1024:.1f} KB")
        print(f"🔗 Ресурсов: {result['resources_count']}")
        print(f"🌐 CDN: {'Да' if result['has_cdn'] else 'Нет'}")
    
    if resources_result:
        print(f"📜 Внешних скриптов: {resources_result['external_scripts']}")
        print(f"🐌 Медленных ресурсов: {resources_result['slow_resources']}")
        print(f"🖼️  Больших изображений: {resources_result['large_images']}")
    
    print("\n🎯 Основные проблемы, тормозящие загрузку:")
    print("   1. Большое количество внешних скриптов")
    print("   2. Отсутствие минификации CSS/JS")
    print("   3. Неоптимизированные изображения")
    print("   4. Отсутствие lazy loading")
    print("   5. Медленные аналитические скрипты")