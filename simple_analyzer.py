#!/usr/bin/env python3
import urllib.request
import urllib.parse
import time
import re
import json
from urllib.parse import urljoin, urlparse

def analyze_site(url):
    print(f"🔍 Анализируем сайт: {url}")
    print("=" * 60)
    
    # Засекаем время загрузки
    start_time = time.time()
    
    try:
        # Получаем страницу
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=30) as response:
            content = response.read()
            load_time = time.time() - start_time
            
            print(f"⏱️  Время загрузки: {load_time:.2f} секунд")
            print(f"📊 Размер страницы: {len(content) / 1024:.1f} KB")
            print(f"🔢 HTTP статус: {response.status}")
            
            # Парсим HTML
            html_content = content.decode('utf-8', errors='ignore')
            
            # Анализируем ресурсы
            resources = {
                'images': [],
                'scripts': [],
                'stylesheets': [],
                'fonts': [],
                'other': []
            }
            
            # Изображения
            img_pattern = r'<img[^>]+src=["\']([^"\']+)["\'][^>]*>'
            images = re.findall(img_pattern, html_content)
            for img in images:
                full_url = urljoin(url, img)
                resources['images'].append(full_url)
            
            # Скрипты
            script_pattern = r'<script[^>]+src=["\']([^"\']+)["\'][^>]*>'
            scripts = re.findall(script_pattern, html_content)
            for script in scripts:
                full_url = urljoin(url, script)
                resources['scripts'].append(full_url)
            
            # Стили
            style_pattern = r'<link[^>]+rel=["\']stylesheet["\'][^>]+href=["\']([^"\']+)["\'][^>]*>'
            styles = re.findall(style_pattern, html_content)
            for style in styles:
                full_url = urljoin(url, style)
                resources['stylesheets'].append(full_url)
            
            # Шрифты
            font_pattern = r'<link[^>]+href=["\']([^"\']*\.(?:woff|woff2|ttf|otf)[^"\']*)["\'][^>]*>'
            fonts = re.findall(font_pattern, html_content)
            for font in fonts:
                full_url = urljoin(url, font)
                resources['fonts'].append(full_url)
            
            print(f"\n📈 Статистика ресурсов:")
            print(f"🖼️  Изображения: {len(resources['images'])}")
            print(f"📜 Скрипты: {len(resources['scripts'])}")
            print(f"🎨 Стили: {len(resources['stylesheets'])}")
            print(f"🔤 Шрифты: {len(resources['fonts'])}")
            
            # Анализируем потенциальные проблемы
            print(f"\n⚠️  Потенциальные проблемы:")
            
            # Проверяем изображения без оптимизации
            unoptimized_images = []
            for img in resources['images']:
                if any(ext in img.lower() for ext in ['.png', '.jpg', '.jpeg']) and not any(ext in img.lower() for ext in ['.webp', '.avif']):
                    unoptimized_images.append(img)
            
            if unoptimized_images:
                print(f"🖼️  Неоптимизированные изображения (PNG/JPG вместо WebP):")
                for img in unoptimized_images[:5]:  # Показываем первые 5
                    print(f"   - {img}")
            
            # Проверяем внешние ресурсы
            external_resources = []
            for category in resources.values():
                for resource in category:
                    if urlparse(resource).netloc != urlparse(url).netloc:
                        external_resources.append(resource)
            
            if external_resources:
                print(f"🌐 Внешние ресурсы:")
                for resource in external_resources[:5]:
                    print(f"   - {resource}")
            
            # Рекомендации
            print(f"\n💡 Рекомендации по оптимизации:")
            
            if load_time > 2.0:
                print(f"   🐌 Время загрузки высокое ({load_time:.2f}s). Рекомендуется:")
                print(f"      - Оптимизировать серверную часть")
                print(f"      - Использовать CDN")
                print(f"      - Минифицировать CSS/JS")
            
            if unoptimized_images:
                print(f"   🖼️  Оптимизировать изображения:")
                print(f"      - Конвертировать в WebP/AVIF")
                print(f"      - Использовать responsive images")
                print(f"      - Применить lazy loading")
            
            if len(resources['scripts']) > 10:
                print(f"   📜 Слишком много скриптов ({len(resources['scripts'])}):")
                print(f"      - Объединить скрипты")
                print(f"      - Использовать HTTP/2 Server Push")
                print(f"      - Применить tree shaking")
            
            # Анализ мета-тегов
            viewport_pattern = r'<meta[^>]+name=["\']viewport["\'][^>]*>'
            description_pattern = r'<meta[^>]+name=["\']description["\'][^>]*>'
            
            viewport = re.search(viewport_pattern, html_content)
            description = re.search(description_pattern, html_content)
            
            print(f"\n📱 SEO и мета-теги:")
            if not viewport:
                print(f"   ❌ Отсутствует viewport meta tag")
            else:
                print(f"   ✅ Viewport meta tag найден")
            
            if not description:
                print(f"   ❌ Отсутствует meta description")
            else:
                print(f"   ✅ Meta description найден")
            
            # Проверяем заголовки
            print(f"\n🔧 HTTP заголовки:")
            important_headers = ['cache-control', 'expires', 'etag', 'last-modified']
            for header in important_headers:
                if header in response.headers:
                    print(f"   ✅ {header}: {response.headers[header]}")
                else:
                    print(f"   ❌ {header}: отсутствует")
            
            # Анализ производительности
            print(f"\n🚀 Анализ производительности:")
            
            # Время до первого байта
            ttfb = load_time
            if ttfb > 0.5:
                print(f"   ⚠️  TTFB высокий: {ttfb:.2f}s (рекомендуется <0.5s)")
            else:
                print(f"   ✅ TTFB хороший: {ttfb:.2f}s")
            
            # Размер страницы
            page_size_mb = len(content) / (1024 * 1024)
            if page_size_mb > 2:
                print(f"   ⚠️  Размер страницы большой: {page_size_mb:.1f}MB (рекомендуется <2MB)")
            else:
                print(f"   ✅ Размер страницы хороший: {page_size_mb:.1f}MB")
            
            # Количество запросов
            total_requests = sum(len(resources[cat]) for cat in resources)
            if total_requests > 50:
                print(f"   ⚠️  Много HTTP запросов: {total_requests} (рекомендуется <50)")
            else:
                print(f"   ✅ Количество запросов хорошее: {total_requests}")
            
            return {
                'load_time': load_time,
                'page_size': len(content),
                'resources': resources,
                'status_code': response.status
            }
            
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    analyze_site(url)