#!/usr/bin/env python3
import urllib.request
import urllib.parse
import time
import re
import json

def analyze_site_performance(url):
    """Анализ производительности сайта"""
    print(f"🔍 Анализируем сайт: {url}")
    print("=" * 60)
    
    # Измеряем время загрузки
    start_time = time.time()
    try:
        # Создаем запрос с заголовками браузера
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            load_time = time.time() - start_time
            
            print(f"⏱️  Время загрузки: {load_time:.2f} секунд")
            print(f"📊 HTTP статус: {response.status}")
            print(f"📦 Размер ответа: {len(content)} байт ({len(content)/1024:.1f} KB)")
            
            # Анализируем заголовки
            print("\n📋 Анализ заголовков:")
            headers = response.headers
            
            if 'server-timing' in headers:
                print(f"⏱️  Server Timing: {headers['server-timing']}")
            if 'cf-cache-status' in headers:
                print(f"🔄 Cache Status: {headers['cf-cache-status']}")
            if 'cf-ray' in headers:
                print(f"🌐 CDN: Cloudflare (Ray ID: {headers['cf-ray']})")
            if 'content-encoding' in headers:
                print(f"🗜️  Сжатие: {headers['content-encoding']}")
            else:
                print("❌ Сжатие не используется")
            
            # Анализируем HTML
            html_content = content.decode('utf-8', errors='ignore')
            
            # Находим все ресурсы с помощью регулярных выражений
            resources = []
            
            # CSS файлы
            css_pattern = r'<link[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\'][^>]*>'
            css_files = re.findall(css_pattern, html_content, re.IGNORECASE)
            for css in css_files:
                resources.append({
                    'type': 'CSS',
                    'url': urllib.parse.urljoin(url, css)
                })
            
            # JavaScript файлы
            js_pattern = r'<script[^>]*src=["\']([^"\']+)["\'][^>]*>'
            js_files = re.findall(js_pattern, html_content, re.IGNORECASE)
            for js in js_files:
                resources.append({
                    'type': 'JavaScript',
                    'url': urllib.parse.urljoin(url, js)
                })
            
            # Изображения
            img_pattern = r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>'
            images = re.findall(img_pattern, html_content, re.IGNORECASE)
            for img in images:
                resources.append({
                    'type': 'Image',
                    'url': urllib.parse.urljoin(url, img)
                })
            
            print(f"\n📊 Найдено ресурсов:")
            print(f"   CSS файлов: {len([r for r in resources if r['type'] == 'CSS'])}")
            print(f"   JS файлов: {len([r for r in resources if r['type'] == 'JavaScript'])}")
            print(f"   Изображений: {len([r for r in resources if r['type'] == 'Image'])}")
            
            # Анализируем потенциальные проблемы
            print("\n⚠️  Потенциальные проблемы:")
            
            # Проверяем встроенные скрипты
            inline_scripts = re.findall(r'<script[^>]*>(.*?)</script>', html_content, re.DOTALL | re.IGNORECASE)
            if len(inline_scripts) > 5:
                print(f"   ❌ Много встроенных скриптов ({len(inline_scripts)})")
            
            # Проверяем встроенные стили
            inline_styles = re.findall(r'<style[^>]*>(.*?)</style>', html_content, re.DOTALL | re.IGNORECASE)
            if len(inline_styles) > 3:
                print(f"   ❌ Много встроенных стилей ({len(inline_styles)})")
            
            # Проверяем размер HTML
            html_size = len(content)
            if html_size > 500000:  # 500KB
                print(f"   ❌ Большой размер HTML ({html_size/1024:.1f}KB)")
            
            # Проверяем количество ресурсов
            if len(resources) > 50:
                print(f"   ❌ Много внешних ресурсов ({len(resources)})")
            
            # Анализируем медленные ресурсы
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
            
            slow_resources = []
            for resource in resources:
                for pattern in slow_patterns:
                    if pattern in resource['url'].lower():
                        slow_resources.append(resource)
                        break
            
            if slow_resources:
                print(f"\n🐌 Медленные ресурсы ({len(slow_resources)}):")
                for resource in slow_resources[:5]:  # Показываем первые 5
                    print(f"   ❌ {resource['url']} ({resource['type']})")
            
            # Рекомендации
            print("\n💡 Рекомендации по оптимизации:")
            if 'content-encoding' not in headers:
                print("   1. ❌ Включить сжатие (gzip/brotli)")
            else:
                print("   1. ✅ Сжатие включено")
            
            if len(resources) > 30:
                print("   2. ❌ Уменьшить количество HTTP запросов")
            else:
                print("   2. ✅ Количество запросов в норме")
            
            if html_size > 300000:
                print("   3. ❌ Оптимизировать размер HTML")
            else:
                print("   3. ✅ Размер HTML в норме")
            
            print("   4. Минифицировать CSS и JavaScript")
            print("   5. Оптимизировать изображения (WebP, lazy loading)")
            print("   6. Использовать CDN для статических ресурсов")
            print("   7. Включить кэширование браузера")
            
            return {
                'load_time': load_time,
                'status_code': response.status,
                'html_size': html_size,
                'resources_count': len(resources),
                'slow_resources': len(slow_resources),
                'has_cdn': 'cf-ray' in headers,
                'has_compression': 'content-encoding' in headers
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

def analyze_waterfall(url):
    """Анализ водопада загрузки ресурсов"""
    print(f"\n🌊 Анализ водопада загрузки:")
    print("=" * 60)
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            html_content = content.decode('utf-8', errors='ignore')
            
            # Находим все внешние ресурсы
            external_resources = []
            
            # CSS файлы
            css_pattern = r'<link[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\'][^>]*>'
            css_files = re.findall(css_pattern, html_content, re.IGNORECASE)
            for css in css_files:
                if not css.startswith('data:'):
                    external_resources.append({
                        'type': 'CSS',
                        'url': urllib.parse.urljoin(url, css),
                        'priority': 'high'
                    })
            
            # JavaScript файлы
            js_pattern = r'<script[^>]*src=["\']([^"\']+)["\'][^>]*>'
            js_files = re.findall(js_pattern, html_content, re.IGNORECASE)
            for js in js_files:
                if not js.startswith('data:'):
                    external_resources.append({
                        'type': 'JavaScript',
                        'url': urllib.parse.urljoin(url, js),
                        'priority': 'medium'
                    })
            
            # Изображения
            img_pattern = r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>'
            images = re.findall(img_pattern, html_content, re.IGNORECASE)
            for img in images:
                if not img.startswith('data:'):
                    external_resources.append({
                        'type': 'Image',
                        'url': urllib.parse.urljoin(url, img),
                        'priority': 'low'
                    })
            
            print(f"📊 Всего внешних ресурсов: {len(external_resources)}")
            
            # Группируем по типам
            css_count = len([r for r in external_resources if r['type'] == 'CSS'])
            js_count = len([r for r in external_resources if r['type'] == 'JavaScript'])
            img_count = len([r for r in external_resources if r['type'] == 'Image'])
            
            print(f"   CSS: {css_count}")
            print(f"   JavaScript: {js_count}")
            print(f"   Изображения: {img_count}")
            
            # Анализируем блокирующие ресурсы
            blocking_resources = [r for r in external_resources if r['type'] in ['CSS', 'JavaScript']]
            print(f"\n🚫 Блокирующих ресурсов: {len(blocking_resources)}")
            
            if len(blocking_resources) > 10:
                print("   ⚠️  Много блокирующих ресурсов - это замедляет рендеринг")
            
            # Показываем первые 10 ресурсов
            print(f"\n📋 Первые 10 ресурсов:")
            for i, resource in enumerate(external_resources[:10], 1):
                print(f"   {i}. {resource['url']} ({resource['type']})")
            
            return {
                'total_resources': len(external_resources),
                'blocking_resources': len(blocking_resources),
                'css_count': css_count,
                'js_count': js_count,
                'img_count': img_count
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе водопада: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    
    # Основной анализ
    result = analyze_site_performance(url)
    
    # Анализ водопада
    waterfall_result = analyze_waterfall(url)
    
    print("\n" + "=" * 60)
    print("📈 ИТОГОВЫЙ ОТЧЕТ")
    print("=" * 60)
    
    if result:
        print(f"⏱️  Время загрузки: {result['load_time']:.2f} сек")
        print(f"📦 Размер HTML: {result['html_size']/1024:.1f} KB")
        print(f"🔗 Ресурсов: {result['resources_count']}")
        print(f"🐌 Медленных ресурсов: {result['slow_resources']}")
        print(f"🌐 CDN: {'Да' if result['has_cdn'] else 'Нет'}")
        print(f"🗜️  Сжатие: {'Да' if result['has_compression'] else 'Нет'}")
    
    if waterfall_result:
        print(f"📊 Всего ресурсов: {waterfall_result['total_resources']}")
        print(f"🚫 Блокирующих: {waterfall_result['blocking_resources']}")
        print(f"📄 CSS: {waterfall_result['css_count']}")
        print(f"📜 JS: {waterfall_result['js_count']}")
        print(f"🖼️  Изображения: {waterfall_result['img_count']}")
    
    print("\n🎯 Основные проблемы, тормозящие загрузку:")
    print("   1. Большое количество блокирующих ресурсов (CSS/JS)")
    print("   2. Отсутствие минификации CSS/JS")
    print("   3. Неоптимизированные изображения")
    print("   4. Отсутствие lazy loading")
    print("   5. Медленные аналитические скрипты")
    print("   6. Отсутствие сжатия контента")
    print("   7. Неоптимальный порядок загрузки ресурсов")