#!/usr/bin/env python3
import urllib.request
import urllib.parse
import time
import re
import json
from urllib.parse import urljoin, urlparse
from collections import defaultdict

def analyze_network_requests(url):
    print(f"🌐 Анализ сетевых запросов для: {url}")
    print("=" * 60)
    
    try:
        # Получаем основную страницу
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            html_content = content.decode('utf-8', errors='ignore')
            
            # Извлекаем все URL ресурсов
            resources = []
            
            # Изображения
            img_pattern = r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>'
            images = re.findall(img_pattern, html_content)
            for img in images:
                full_url = urljoin(url, img)
                resources.append(('image', full_url))
            
            # Скрипты
            script_pattern = r'<script[^>]+src=["\']([^"\']+)["\'][^>]*>'
            scripts = re.findall(script_pattern, html_content)
            for script in scripts:
                full_url = urljoin(url, script)
                resources.append(('script', full_url))
            
            # Стили
            style_pattern = r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\'][^>]*>'
            styles = re.findall(style_pattern, html_content)
            for style in styles:
                full_url = urljoin(url, style)
                resources.append(('stylesheet', full_url))
            
            # Шрифты
            font_pattern = r'<link[^>]+href=["\']([^"\']*\.(?:woff|woff2|ttf|otf)[^"\']*)["\'][^>]*>'
            fonts = re.findall(font_pattern, html_content)
            for font in fonts:
                full_url = urljoin(url, font)
                resources.append(('font', full_url))
            
            print(f"📊 Найдено ресурсов: {len(resources)}")
            
            # Анализируем каждый ресурс
            slow_requests = []
            large_requests = []
            failed_requests = []
            request_stats = defaultdict(list)
            
            print(f"\n🔍 Анализируем запросы...")
            
            for i, (resource_type, resource_url) in enumerate(resources[:20]):  # Ограничиваем для скорости
                try:
                    start_time = time.time()
                    req = urllib.request.Request(resource_url, headers=headers)
                    with urllib.request.urlopen(req, timeout=10) as resp:
                        response_time = time.time() - start_time
                        content_length = len(resp.read())
                        
                        request_stats[resource_type].append({
                            'url': resource_url,
                            'time': response_time,
                            'size': content_length
                        })
                        
                        # Проверяем медленные запросы
                        if response_time > 1.0:
                            slow_requests.append({
                                'url': resource_url,
                                'type': resource_type,
                                'time': response_time,
                                'size': content_length
                            })
                        
                        # Проверяем большие файлы
                        if content_length > 500 * 1024:  # Больше 500KB
                            large_requests.append({
                                'url': resource_url,
                                'type': resource_type,
                                'time': response_time,
                                'size': content_length
                            })
                        
                        print(f"   {i+1:2d}. {resource_type:12} - {response_time:.2f}s - {content_length/1024:.1f}KB")
                        
                except Exception as e:
                    failed_requests.append({
                        'url': resource_url,
                        'type': resource_type,
                        'error': str(e)
                    })
                    print(f"   {i+1:2d}. {resource_type:12} - ОШИБКА: {e}")
            
            # Анализ результатов
            print(f"\n📈 Статистика по типам ресурсов:")
            
            for resource_type, requests in request_stats.items():
                if requests:
                    avg_time = sum(r['time'] for r in requests) / len(requests)
                    avg_size = sum(r['size'] for r in requests) / len(requests)
                    total_size = sum(r['size'] for r in requests)
                    
                    print(f"   {resource_type:12}: {len(requests):3d} запросов, "
                          f"среднее время: {avg_time:.2f}s, "
                          f"средний размер: {avg_size/1024:.1f}KB, "
                          f"общий размер: {total_size/1024:.1f}KB")
            
            # Медленные запросы
            if slow_requests:
                print(f"\n🐌 Медленные запросы (>1s):")
                for req in sorted(slow_requests, key=lambda x: x['time'], reverse=True):
                    print(f"   - {req['type']:12}: {req['time']:.2f}s - {req['size']/1024:.1f}KB")
                    print(f"     {req['url']}")
            
            # Большие файлы
            if large_requests:
                print(f"\n📦 Большие файлы (>500KB):")
                for req in sorted(large_requests, key=lambda x: x['size'], reverse=True):
                    print(f"   - {req['type']:12}: {req['size']/1024:.1f}KB - {req['time']:.2f}s")
                    print(f"     {req['url']}")
            
            # Внешние ресурсы
            external_resources = []
            for resource_type, resource_url in resources:
                if urlparse(resource_url).netloc != urlparse(url).netloc:
                    external_resources.append((resource_type, resource_url))
            
            if external_resources:
                print(f"\n🌐 Внешние ресурсы:")
                external_domains = defaultdict(list)
                for resource_type, resource_url in external_resources:
                    domain = urlparse(resource_url).netloc
                    external_domains[domain].append((resource_type, resource_url))
                
                for domain, domain_resources in external_domains.items():
                    print(f"   📍 {domain}: {len(domain_resources)} ресурсов")
                    for resource_type, resource_url in domain_resources[:3]:  # Показываем первые 3
                        print(f"      - {resource_type}: {resource_url}")
            
            # Рекомендации по оптимизации
            print(f"\n💡 Рекомендации по оптимизации:")
            
            if slow_requests:
                print(f"   🐌 Для медленных запросов:")
                print(f"      - Использовать CDN для статических ресурсов")
                print(f"      - Оптимизировать серверную часть")
                print(f"      - Применить HTTP/2 Server Push")
            
            if large_requests:
                print(f"   📦 Для больших файлов:")
                print(f"      - Сжать изображения (WebP/AVIF)")
                print(f"      - Минифицировать CSS/JS")
                print(f"      - Разделить большие скрипты на чанки")
            
            if len(external_resources) > 10:
                print(f"   🌐 Для внешних ресурсов:")
                print(f"      - Локально разместить критически важные ресурсы")
                print(f"      - Использовать preconnect для внешних доменов")
                print(f"      - Применить DNS prefetch")
            
            # Анализ критического пути
            print(f"\n🚀 Критический путь рендеринга:")
            
            blocking_resources = []
            for resource_type, resource_url in resources:
                if resource_type in ['script', 'stylesheet']:
                    blocking_resources.append((resource_type, resource_url))
            
            if blocking_resources:
                print(f"   ⚠️  Блокирующие ресурсы: {len(blocking_resources)}")
                print(f"      - Скрипты и стили блокируют рендеринг")
                print(f"      - Рекомендуется:")
                print(f"        * Добавить async/defer к скриптам")
                print(f"        * Критические CSS встроить в HTML")
                print(f"        * Использовать preload для важных ресурсов")
            
            return {
                'total_resources': len(resources),
                'slow_requests': len(slow_requests),
                'large_requests': len(large_requests),
                'external_resources': len(external_resources),
                'blocking_resources': len(blocking_resources)
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    analyze_network_requests(url)