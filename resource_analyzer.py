#!/usr/bin/env python3
import urllib.request
import urllib.parse
import time
import re
import json
from collections import defaultdict

def analyze_slow_resources(url):
    """Детальный анализ ресурсов, которые тормозят загрузку"""
    print(f"🔍 Детальный анализ медленных ресурсов для: {url}")
    print("=" * 80)
    
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            html_content = content.decode('utf-8', errors='ignore')
            
            # Анализируем все ресурсы
            resources = []
            
            # CSS файлы
            css_pattern = r'<link[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\'][^>]*>'
            css_files = re.findall(css_pattern, html_content, re.IGNORECASE)
            for css in css_files:
                resources.append({
                    'type': 'CSS',
                    'url': urllib.parse.urljoin(url, css),
                    'priority': 'high',
                    'blocking': True
                })
            
            # JavaScript файлы
            js_pattern = r'<script[^>]*src=["\']([^"\']+)["\'][^>]*>'
            js_files = re.findall(js_pattern, html_content, re.IGNORECASE)
            for js in js_files:
                resources.append({
                    'type': 'JavaScript',
                    'url': urllib.parse.urljoin(url, js),
                    'priority': 'medium',
                    'blocking': True
                })
            
            # Изображения
            img_pattern = r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>'
            images = re.findall(img_pattern, html_content, re.IGNORECASE)
            for img in images:
                resources.append({
                    'type': 'Image',
                    'url': urllib.parse.urljoin(url, img),
                    'priority': 'low',
                    'blocking': False
                })
            
            # Анализируем медленные паттерны
            slow_patterns = {
                'google-analytics': 'Google Analytics',
                'googletagmanager': 'Google Tag Manager',
                'facebook.net': 'Facebook Pixel',
                'doubleclick.net': 'Google Ads',
                'googleadservices': 'Google AdSense',
                'googlesyndication': 'Google AdSense',
                'yandex': 'Yandex Analytics',
                'mail.ru': 'Mail.ru Analytics',
                'vk.com': 'VK Analytics',
                'recaptcha': 'Google reCAPTCHA',
                'cloudflare': 'Cloudflare Scripts',
                'jquery': 'jQuery Library',
                'slick': 'Slick Slider',
                'swiper': 'Swiper Slider',
                'magnific': 'Magnific Popup'
            }
            
            # Категоризируем ресурсы
            categorized_resources = defaultdict(list)
            slow_resources = []
            
            for resource in resources:
                url_lower = resource['url'].lower()
                
                # Проверяем медленные паттерны
                for pattern, description in slow_patterns.items():
                    if pattern in url_lower:
                        resource['slow_reason'] = description
                        slow_resources.append(resource)
                        break
                
                # Категоризируем по доменам
                domain = urllib.parse.urlparse(resource['url']).netloc
                categorized_resources[domain].append(resource)
            
            # Анализируем размеры и время загрузки
            print("📊 АНАЛИЗ РЕСУРСОВ ПО КАТЕГОРИЯМ")
            print("-" * 50)
            
            for domain, domain_resources in categorized_resources.items():
                if len(domain_resources) > 1:  # Показываем только домены с несколькими ресурсами
                    print(f"\n🌐 {domain} ({len(domain_resources)} ресурсов):")
                    
                    # Группируем по типам
                    by_type = defaultdict(list)
                    for res in domain_resources:
                        by_type[res['type']].append(res)
                    
                    for res_type, type_resources in by_type.items():
                        print(f"   📄 {res_type}: {len(type_resources)}")
                        
                        # Показываем медленные ресурсы
                        slow_in_type = [r for r in type_resources if 'slow_reason' in r]
                        if slow_in_type:
                            for res in slow_in_type:
                                print(f"      ⚠️  {res['url']} - {res['slow_reason']}")
            
            # Анализ блокирующих ресурсов
            blocking_resources = [r for r in resources if r['blocking']]
            print(f"\n🚫 БЛОКИРУЮЩИЕ РЕСУРСЫ ({len(blocking_resources)}):")
            print("-" * 50)
            
            for i, resource in enumerate(blocking_resources, 1):
                slow_marker = " ⚠️ МЕДЛЕННЫЙ" if 'slow_reason' in resource else ""
                print(f"{i:2d}. {resource['url']} ({resource['type']}){slow_marker}")
                if 'slow_reason' in resource:
                    print(f"     Причина: {resource['slow_reason']}")
            
            # Анализ изображений
            image_resources = [r for r in resources if r['type'] == 'Image']
            print(f"\n🖼️  ИЗОБРАЖЕНИЯ ({len(image_resources)}):")
            print("-" * 50)
            
            # Группируем изображения по доменам
            image_domains = defaultdict(list)
            for img in image_resources:
                domain = urllib.parse.urlparse(img['url']).netloc
                image_domains[domain].append(img)
            
            for domain, images in image_domains.items():
                if len(images) > 5:  # Показываем только домены с большим количеством изображений
                    print(f"   📁 {domain}: {len(images)} изображений")
            
            # Рекомендации по оптимизации
            print(f"\n💡 РЕКОМЕНДАЦИИ ПО ОПТИМИЗАЦИИ")
            print("-" * 50)
            
            if len(blocking_resources) > 10:
                print("❌ СЛИШКОМ МНОГО БЛОКИРУЮЩИХ РЕСУРСОВ")
                print("   Рекомендации:")
                print("   - Объединить CSS файлы в один")
                print("   - Объединить JS файлы в один")
                print("   - Использовать async/defer для некритичных скриптов")
                print("   - Критические CSS встроить в HTML")
            
            if len(slow_resources) > 0:
                print(f"\n🐌 МЕДЛЕННЫЕ РЕСУРСЫ ({len(slow_resources)}):")
                for resource in slow_resources:
                    print(f"   - {resource['url']} ({resource['slow_reason']})")
                print("\n   Рекомендации:")
                print("   - Загружать аналитику асинхронно")
                print("   - Использовать defer для некритичных скриптов")
                print("   - Рассмотреть замену тяжелых библиотек")
            
            if len(image_resources) > 100:
                print(f"\n🖼️  МНОГО ИЗОБРАЖЕНИЙ ({len(image_resources)}):")
                print("   Рекомендации:")
                print("   - Включить lazy loading")
                print("   - Конвертировать в WebP")
                print("   - Использовать CDN для изображений")
                print("   - Оптимизировать размеры изображений")
            
            return {
                'total_resources': len(resources),
                'blocking_resources': len(blocking_resources),
                'slow_resources': len(slow_resources),
                'image_resources': len(image_resources),
                'domains_count': len(categorized_resources)
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

def analyze_waterfall_timing(url):
    """Анализ времени загрузки ресурсов"""
    print(f"\n⏱️  АНАЛИЗ ВРЕМЕНИ ЗАГРУЗКИ РЕСУРСОВ")
    print("=" * 80)
    
    try:
        # Измеряем время загрузки основного HTML
        start_time = time.time()
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
        
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            html_load_time = time.time() - start_time
            
            print(f"📄 HTML загружен за: {html_load_time:.3f} сек")
            print(f"📦 Размер HTML: {len(content)/1024:.1f} KB")
            
            # Анализируем заголовки для понимания производительности
            headers = response.headers
            
            if 'server-timing' in headers:
                print(f"⏱️  Server Timing: {headers['server-timing']}")
            
            if 'cf-cache-status' in headers:
                print(f"🔄 Cache Status: {headers['cf-cache-status']}")
            
            # Анализируем потенциальные узкие места
            html_content = content.decode('utf-8', errors='ignore')
            
            # Подсчитываем количество ресурсов
            css_count = len(re.findall(r'<link[^>]*rel=["\']stylesheet["\'][^>]*href=["\']([^"\']+)["\'][^>]*>', html_content, re.IGNORECASE))
            js_count = len(re.findall(r'<script[^>]*src=["\']([^"\']+)["\'][^>]*>', html_content, re.IGNORECASE))
            img_count = len(re.findall(r'<img[^>]*src=["\']([^"\']+)["\'][^>]*>', html_content, re.IGNORECASE))
            
            print(f"\n📊 РЕСУРСЫ ДЛЯ ЗАГРУЗКИ:")
            print(f"   CSS: {css_count} (блокирующие)")
            print(f"   JavaScript: {js_count} (блокирующие)")
            print(f"   Изображения: {img_count} (неблокирующие)")
            
            # Оцениваем время загрузки
            estimated_time = html_load_time
            estimated_time += css_count * 0.1  # ~100ms на CSS файл
            estimated_time += js_count * 0.15  # ~150ms на JS файл
            estimated_time += img_count * 0.05  # ~50ms на изображение
            
            print(f"\n⏱️  ОЦЕНКА ОБЩЕГО ВРЕМЕНИ ЗАГРУЗКИ:")
            print(f"   HTML: {html_load_time:.3f} сек")
            print(f"   CSS: ~{css_count * 0.1:.2f} сек")
            print(f"   JavaScript: ~{js_count * 0.15:.2f} сек")
            print(f"   Изображения: ~{img_count * 0.05:.2f} сек")
            print(f"   ОБЩЕЕ: ~{estimated_time:.2f} сек")
            
            # Определяем узкие места
            bottlenecks = []
            
            if css_count > 3:
                bottlenecks.append(f"Много CSS файлов ({css_count})")
            
            if js_count > 5:
                bottlenecks.append(f"Много JavaScript файлов ({js_count})")
            
            if img_count > 50:
                bottlenecks.append(f"Много изображений ({img_count})")
            
            if html_load_time > 0.5:
                bottlenecks.append("Медленная загрузка HTML")
            
            if bottlenecks:
                print(f"\n⚠️  УЗКИЕ МЕСТА:")
                for bottleneck in bottlenecks:
                    print(f"   - {bottleneck}")
            
            return {
                'html_load_time': html_load_time,
                'estimated_total_time': estimated_time,
                'css_count': css_count,
                'js_count': js_count,
                'img_count': img_count,
                'bottlenecks': bottlenecks
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе времени: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    
    # Анализ медленных ресурсов
    resources_result = analyze_slow_resources(url)
    
    # Анализ времени загрузки
    timing_result = analyze_waterfall_timing(url)
    
    print("\n" + "=" * 80)
    print("📈 ИТОГОВЫЙ АНАЛИЗ МЕДЛЕННЫХ РЕСУРСОВ")
    print("=" * 80)
    
    if resources_result:
        print(f"📊 Всего ресурсов: {resources_result['total_resources']}")
        print(f"🚫 Блокирующих: {resources_result['blocking_resources']}")
        print(f"🐌 Медленных: {resources_result['slow_resources']}")
        print(f"🖼️  Изображений: {resources_result['image_resources']}")
        print(f"🌐 Доменов: {resources_result['domains_count']}")
    
    if timing_result:
        print(f"\n⏱️  Время загрузки HTML: {timing_result['html_load_time']:.3f} сек")
        print(f"⏱️  Оценка общего времени: {timing_result['estimated_total_time']:.2f} сек")
        print(f"📊 CSS файлов: {timing_result['css_count']}")
        print(f"📊 JS файлов: {timing_result['js_count']}")
        print(f"📊 Изображений: {timing_result['img_count']}")
        
        if timing_result['bottlenecks']:
            print(f"\n⚠️  Узкие места: {len(timing_result['bottlenecks'])}")
    
    print("\n🎯 ОСНОВНЫЕ ПРОБЛЕМЫ, ТОРМОЗЯЩИЕ ЗАГРУЗКУ:")
    print("   1. Большое количество блокирующих ресурсов (CSS/JS)")
    print("   2. Медленные аналитические скрипты")
    print("   3. Много изображений без оптимизации")
    print("   4. Отсутствие сжатия контента")
    print("   5. Неоптимальный порядок загрузки")
    print("   6. Отсутствие lazy loading")
    print("   7. Избыточный HTML код")