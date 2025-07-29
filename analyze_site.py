#!/usr/bin/env python3
import requests
import time
from bs4 import BeautifulSoup
import re
from urllib.parse import urljoin, urlparse
import json

def analyze_site(url):
    print(f"🔍 Анализируем сайт: {url}")
    print("=" * 60)
    
    # Засекаем время загрузки
    start_time = time.time()
    
    try:
        # Получаем страницу
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=30)
        load_time = time.time() - start_time
        
        print(f"⏱️  Время загрузки: {load_time:.2f} секунд")
        print(f"📊 Размер страницы: {len(response.content) / 1024:.1f} KB")
        print(f"🔢 HTTP статус: {response.status_code}")
        
        # Парсим HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Анализируем ресурсы
        resources = {
            'images': [],
            'scripts': [],
            'stylesheets': [],
            'fonts': [],
            'other': []
        }
        
        # Изображения
        images = soup.find_all('img')
        for img in images:
            src = img.get('src') or img.get('data-src')
            if src:
                full_url = urljoin(url, src)
                resources['images'].append(full_url)
        
        # Скрипты
        scripts = soup.find_all('script')
        for script in scripts:
            src = script.get('src')
            if src:
                full_url = urljoin(url, src)
                resources['scripts'].append(full_url)
        
        # Стили
        stylesheets = soup.find_all('link', rel='stylesheet')
        for style in stylesheets:
            href = style.get('href')
            if href:
                full_url = urljoin(url, href)
                resources['stylesheets'].append(full_url)
        
        # Шрифты
        fonts = soup.find_all('link', rel='preload')
        for font in fonts:
            href = font.get('href')
            if href and ('woff' in href or 'ttf' in href or 'otf' in href):
                full_url = urljoin(url, href)
                resources['fonts'].append(full_url)
        
        print(f"\n📈 Статистика ресурсов:")
        print(f"🖼️  Изображения: {len(resources['images'])}")
        print(f"📜 Скрипты: {len(resources['scripts'])}")
        print(f"🎨 Стили: {len(resources['stylesheets'])}")
        print(f"🔤 Шрифты: {len(resources['fonts'])}")
        
        # Анализируем потенциальные проблемы
        print(f"\n⚠️  Потенциальные проблемы:")
        
        # Проверяем размер скриптов
        large_scripts = []
        for script in resources['scripts']:
            try:
                script_response = requests.head(script, timeout=5)
                if 'content-length' in script_response.headers:
                    size = int(script_response.headers['content-length'])
                    if size > 100 * 1024:  # Больше 100KB
                        large_scripts.append((script, size))
            except:
                pass
        
        if large_scripts:
            print(f"📦 Большие скрипты (>100KB):")
            for script, size in sorted(large_scripts, key=lambda x: x[1], reverse=True):
                print(f"   - {script} ({size/1024:.1f}KB)")
        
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
        
        if large_scripts:
            print(f"   📦 Оптимизировать большие скрипты:")
            print(f"      - Минифицировать JavaScript")
            print(f"      - Использовать lazy loading")
            print(f"      - Разделить на чанки")
        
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
        meta_tags = soup.find_all('meta')
        viewport = soup.find('meta', attrs={'name': 'viewport'})
        description = soup.find('meta', attrs={'name': 'description'})
        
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
        
        return {
            'load_time': load_time,
            'page_size': len(response.content),
            'resources': resources,
            'status_code': response.status_code
        }
        
    except Exception as e:
        print(f"❌ Ошибка при анализе: {e}")
        return None

if __name__ == "__main__":
    url = "https://jabko.ua/apple-airpods/apple-airpods-pro/apple-airpods-pro-2-usb-c-charging-case-2023"
    analyze_site(url)