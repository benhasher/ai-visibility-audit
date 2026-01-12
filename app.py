"""
AI Visibility Audit Tool - Backend
Simple Flask API for beginners
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from bs4 import BeautifulSoup
import re
import json
from datetime import datetime

# Create Flask app
app = Flask(__name__)
CORS(app)  # Allow frontend to connect

@app.route('/')
def home():
    """Home route - check if API is working"""
    return jsonify({
        "message": "AI Eyes API is running!",
        "status": "active",
        "endpoints": {
            "/api/audit": "POST - Audit a product URL",
            "/api/health": "GET - Check API health"
        }
    })

@app.route('/api/health', methods=['GET'])
def health_check():
    """Check if API is healthy"""
    return jsonify({
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    })

@app.route('/api/audit', methods=['POST'])
def audit_url():
    """
    Main audit endpoint
    Expects JSON: {"url": "https://example.com/product"}
    """
    try:
        # Get URL from request
        data = request.json
        if not data or 'url' not in data:
            return jsonify({"error": "Please provide a URL"}), 400
        
        url = data['url']
        
        # Simple validation
        if not url.startswith(('http://', 'https://')):
            return jsonify({"error": "Invalid URL format"}), 400
        
        print(f"Auditing URL: {url}")
        
        # Perform audit
        audit_result = perform_audit(url)
        
        return jsonify(audit_result)
        
    except Exception as e:
        return jsonify({
            "error": str(e),
            "message": "Something went wrong"
        }), 500

def perform_audit(url):
    """Main audit function - simple version for beginners"""
    
    # Create result structure
    result = {
        "url": url,
        "audit_date": datetime.now().isoformat(),
        "overall_score": 0,
        "checks": [],
        "recommendations": [],
        "ai_preview": ""
    }
    
    try:
        # Fetch the webpage
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Run checks
        checks = []
        
        # 1. Check for title
        title = soup.title.string if soup.title else "No title found"
        checks.append({
            "name": "Page Title",
            "passed": bool(soup.title),
            "score": 10 if soup.title else 0,
            "details": f"Title: {title[:50]}..." if soup.title else "Missing title tag"
        })
        
        # 2. Check for meta description
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        checks.append({
            "name": "Meta Description",
            "passed": bool(meta_desc),
            "score": 10 if meta_desc else 0,
            "details": meta_desc['content'][:100] + "..." if meta_desc else "Missing meta description"
        })
        
        # 3. Check for heading structure
        h1_tags = soup.find_all('h1')
        checks.append({
            "name": "Heading Structure",
            "passed": len(h1_tags) > 0,
            "score": min(len(h1_tags) * 5, 10),
            "details": f"Found {len(h1_tags)} H1 tag(s)"
        })
        
        # 4. Check for images with alt text
        images = soup.find_all('img')
        images_with_alt = [img for img in images if img.get('alt')]
        alt_score = (len(images_with_alt) / max(len(images), 1)) * 10
        checks.append({
            "name": "Image Alt Text",
            "passed": alt_score >= 5,
            "score": round(alt_score, 1),
            "details": f"{len(images_with_alt)}/{len(images)} images have alt text"
        })
        
        # 5. Check for product name
        product_name = "Unknown"
        # Look for product in common selectors
        for selector in ['h1', '.product-title', '[itemprop="name"]']:
            element = soup.select_one(selector)
            if element:
                product_name = element.get_text(strip=True)
                break
        
        checks.append({
            "name": "Product Identification",
            "passed": product_name != "Unknown",
            "score": 10 if product_name != "Unknown" else 0,
            "details": f"Product: {product_name[:50]}..."
        })
        
        # 6. Check for price
        price_found = False
        # Add to perform_audit function after existing checks:

        # 8. Check for structured data (schema.org)
        schema_scripts = soup.find_all('script', {'type': 'application/ld+json'})
        checks.append({
            "name": "Structured Data",
            "passed": len(schema_scripts) > 0,
            "score": min(len(schema_scripts) * 3, 10),
            "details": f"Found {len(schema_scripts)} schema.org script(s)"
        })
        
        # 9. Check for FAQ content
        faq_keywords = ['faq', 'f.a.q', 'questions', 'answers']
        faq_found = any(keyword in page_text.lower() for keyword in faq_keywords)
        checks.append({
            "name": "FAQ Content",
            "passed": faq_found,
            "score": 10 if faq_found else 0,
            "details": "FAQ section found" if faq_found else "No FAQ section detected"
        })
        
        # 10. Check for reviews
        review_keywords = ['review', 'rating', 'testimonial', 'stars']
        review_found = any(keyword in page_text.lower() for keyword in review_keywords)
        checks.append({
            "name": "Customer Reviews",
            "passed": review_found,
            "score": 10 if review_found else 0,
            "details": "Customer reviews found" if review_found else "No reviews detected"
        })
        price_text = "Not found"
        # Look for price patterns
        price_patterns = [r'\$\d+\.?\d*', r'€\d+\.?\d*', r'£\d+\.?\d*']
        page_text = soup.get_text()
        
        for pattern in price_patterns:
            match = re.search(pattern, page_text)
            if match:
                price_found = True
                price_text = match.group()
                break
        
        checks.append({
            "name": "Price Visibility",
            "passed": price_found,
            "score": 10 if price_found else 0,
            "details": f"Price: {price_text}" if price_found else "Price not found"
        })
        
        # 7. Check for product description
        description = ""
        # Look in common description locations
        for selector in ['.description', '#description', '[itemprop="description"]', 'main p']:
            element = soup.select_one(selector)
            if element:
                description = element.get_text(strip=True)[:200]
                break
        
        desc_score = min(len(description) / 5, 10)  # Score based on length
        checks.append({
            "name": "Product Description",
            "passed": len(description) > 20,
            "score": round(desc_score, 1),
            "details": f"Description: {description[:100]}..." if description else "Description too short or missing"
        })
        
        # Calculate overall score
        total_score = sum(check['score'] for check in checks)
        max_score = len(checks) * 10
        overall_score = (total_score / max_score) * 100
        
        # Generate AI preview
        ai_preview = generate_ai_preview(product_name, price_text, description)
        
        # Generate recommendations
        recommendations = generate_recommendations(checks)
        
        # Compile final result
        result.update({
            "overall_score": round(overall_score, 1),
            "checks": checks,
            "recommendations": recommendations,
            "ai_preview": ai_preview,
            "product_info": {
                "name": product_name,
                "price": price_text,
                "description_preview": description[:150] + "..." if description else "No description"
            }
        })
        
    except requests.exceptions.RequestException as e:
        result["error"] = f"Failed to fetch URL: {str(e)}"
        result["overall_score"] = 0
    except Exception as e:
        result["error"] = f"Audit error: {str(e)}"
        result["overall_score"] = 0
    
    return result

def generate_ai_preview(name, price, description):
    """Generate what AI might see"""
    preview = f"AI Assistant would see:\n\n"
    preview += f"Product: {name}\n"
    preview += f"Price: {price}\n"
    preview += f"Description: {description[:100]}..." if description else "Description: Not available\n"
    preview += "\n---\n"
    preview += "Recommendation: "
    
    if name != "Unknown" and price != "Not found" and description:
        preview += "This product is well-optimized for AI discovery!"
    else:
        preview += "Add missing information to improve AI visibility."
    
    return preview

def generate_recommendations(checks):
    """Generate simple recommendations"""
    recommendations = []
    
    for check in checks:
        if not check['passed'] or check['score'] < 5:
            rec = {
                "category": check['name'],
                "priority": "high" if check['score'] < 3 else "medium",
                "action": get_recommendation_action(check['name']),
                "impact": "Improves AI visibility significantly"
            }
            recommendations.append(rec)
    
    return recommendations[:3]  # Return top 3

def get_recommendation_action(category):
    """Get action for recommendation"""
    actions = {
        "Page Title": "Add a descriptive title (50-60 characters)",
        "Meta Description": "Add meta description (150-160 characters)",
        "Heading Structure": "Use H1 for product name",
        "Image Alt Text": "Add alt text to product images",
        "Product Identification": "Clearly display product name in H1",
        "Price Visibility": "Show price prominently with currency symbol",
        "Product Description": "Write detailed description (200+ words)"
    }
    return actions.get(category, "Improve this element")

# Run the app
if __name__ == '__main__':
    print("Starting AI Eyes API...")
    print("Visit: http://localhost:5000")
    print("API Docs: http://localhost:5000/")
    app.run(debug=True, host='0.0.0.0', port=5000)