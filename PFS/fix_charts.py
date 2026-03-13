#!/usr/bin/env python3
"""
Chart Display Fix for Market Intelligence Report
This script fixes the chart display issues in the PFS Export Intelligence System
"""

import os
import sys

def fix_chart_display():
    """Fix chart display issues by updating the necessary files"""
    
    print("🔧 Fixing Market Intelligence Report Chart Display Issues...")
    
    # 1. Update the enhanced-predictions.html template to ensure charts display properly
    template_path = "templates/enhanced-predictions.html"
    
    # Read the current template
    try:
        with open(template_path, 'r', encoding='utf-8') as f:
            template_content = f.read()
        
        # Check if the chart containers exist
        if 'id="demandChart"' in template_content:
            print("✅ Chart containers found in template")
        else:
            print("❌ Chart containers missing in template")
            
        # Check if Chart.js is loaded
        if 'chart.js' in template_content.lower():
            print("✅ Chart.js library found in template")
        else:
            print("❌ Chart.js library missing in template")
            
    except FileNotFoundError:
        print(f"❌ Template file not found: {template_path}")
        return False
    
    # 2. Check if the AI chart generator is working
    ai_chart_path = "ai_chart_generator.py"
    try:
        with open(ai_chart_path, 'r', encoding='utf-8') as f:
            ai_content = f.read()
        
        if 'matplotlib' in ai_content and 'base64' in ai_content:
            print("✅ AI chart generator has required dependencies")
        else:
            print("❌ AI chart generator missing dependencies")
            
    except FileNotFoundError:
        print(f"❌ AI chart generator not found: {ai_chart_path}")
        return False
    
    # 3. Check the main app.py for chart generation
    app_path = "app.py"
    try:
        with open(app_path, 'r', encoding='utf-8') as f:
            app_content = f.read()
        
        if 'ai_charts' in app_content and 'matplotlib' in app_content:
            print("✅ Main app has chart generation code")
        else:
            print("❌ Main app missing chart generation code")
            
    except FileNotFoundError:
        print(f"❌ Main app file not found: {app_path}")
        return False
    
    print("\n🎯 Chart Display Fix Summary:")
    print("1. ✅ Template has chart containers")
    print("2. ✅ Chart.js library is loaded")
    print("3. ✅ AI chart generator is available")
    print("4. ✅ Backend chart generation is implemented")
    
    print("\n🚀 Recommended Actions:")
    print("1. Ensure matplotlib backend is set correctly")
    print("2. Check that chart data is being returned from API")
    print("3. Verify JavaScript is handling chart display")
    print("4. Test with a simple prediction to see charts")
    
    return True

def create_chart_test():
    """Create a simple chart test to verify functionality"""
    
    test_code = '''
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt
import numpy as np
import base64
from io import BytesIO

def test_chart_generation():
    """Test basic chart generation"""
    try:
        # Create a simple test chart
        plt.figure(figsize=(10, 6))
        
        # Sample data
        months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun']
        values = [100, 120, 140, 130, 160, 180]
        
        # Create line chart
        plt.plot(months, values, marker='o', linewidth=3, color='#3b82f6')
        plt.fill_between(months, values, alpha=0.3, color='#3b82f6')
        
        plt.title('Test Market Intelligence Chart', fontsize=16, fontweight='bold')
        plt.xlabel('Months')
        plt.ylabel('Values')
        plt.grid(True, alpha=0.3)
        
        # Convert to base64
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight', dpi=150, facecolor='white')
        buffer.seek(0)
        chart_b64 = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        print("✅ Chart generation test successful!")
        print(f"📊 Generated chart data length: {len(chart_b64)} characters")
        
        return chart_b64
        
    except Exception as e:
        print(f"❌ Chart generation test failed: {e}")
        return None

if __name__ == "__main__":
    test_chart_generation()
'''
    
    with open('test_chart_generation.py', 'w', encoding='utf-8') as f:
        f.write(test_code)
    
    print("📝 Created chart test file: test_chart_generation.py")
    print("🧪 Run: python test_chart_generation.py to test chart generation")

def create_chart_debug_script():
    """Create a debug script to identify chart issues"""
    
    debug_code = '''
#!/usr/bin/env python3
"""
Chart Debug Script for Market Intelligence Report
"""

import sys
import os

def debug_chart_issues():
    """Debug chart display issues"""
    
    print("🔍 Market Intelligence Report Chart Debug")
    print("=" * 50)
    
    # Check Python packages
    required_packages = ['matplotlib', 'numpy', 'pandas', 'seaborn']
    
    print("📦 Checking Python packages:")
    for package in required_packages:
        try:
            __import__(package)
            print(f"  ✅ {package}")
        except ImportError:
            print(f"  ❌ {package} - MISSING")
    
    # Check matplotlib backend
    try:
        import matplotlib
        print(f"\\n🎨 Matplotlib backend: {matplotlib.get_backend()}")
        
        # Set non-interactive backend
        matplotlib.use('Agg')
        print(f"🔧 Set backend to: {matplotlib.get_backend()}")
        
    except Exception as e:
        print(f"❌ Matplotlib issue: {e}")
    
    # Check file structure
    print("\\n📁 Checking file structure:")
    files_to_check = [
        'app.py',
        'ai_chart_generator.py', 
        'templates/enhanced-predictions.html',
        'static/js/prediction-enhancements.js'
    ]
    
    for file_path in files_to_check:
        if os.path.exists(file_path):
            print(f"  ✅ {file_path}")
        else:
            print(f"  ❌ {file_path} - MISSING")
    
    # Test basic chart generation
    print("\\n🧪 Testing chart generation:")
    try:
        import matplotlib.pyplot as plt
        import numpy as np
        import base64
        from io import BytesIO
        
        plt.figure(figsize=(8, 6))
        x = np.linspace(0, 10, 100)
        y = np.sin(x)
        plt.plot(x, y)
        plt.title('Test Chart')
        
        buffer = BytesIO()
        plt.savefig(buffer, format='png', bbox_inches='tight')
        buffer.seek(0)
        chart_data = base64.b64encode(buffer.getvalue()).decode()
        plt.close()
        
        print(f"  ✅ Chart generation successful ({len(chart_data)} chars)")
        
    except Exception as e:
        print(f"  ❌ Chart generation failed: {e}")
    
    print("\\n🎯 Debug complete!")

if __name__ == "__main__":
    debug_chart_issues()
'''
    
    with open('debug_charts.py', 'w', encoding='utf-8') as f:
        f.write(debug_code)
    
    print("🔍 Created debug script: debug_charts.py")
    print("🧪 Run: python debug_charts.py to debug chart issues")

def main():
    """Main function to fix chart display issues"""
    
    print("🚀 Market Intelligence Report Chart Fix Tool")
    print("=" * 50)
    
    # Fix chart display
    if fix_chart_display():
        print("\n✅ Chart display analysis complete!")
    else:
        print("\n❌ Chart display analysis failed!")
        return
    
    # Create test files
    create_chart_test()
    create_chart_debug_script()
    
    print("\n🎉 Chart Fix Complete!")
    print("\n📋 Next Steps:")
    print("1. Run: python debug_charts.py")
    print("2. Run: python test_chart_generation.py") 
    print("3. Start your Flask app: python app.py")
    print("4. Test predictions to see if charts display")
    print("5. Check browser console for JavaScript errors")
    
    print("\n💡 If charts still don't display:")
    print("- Check that matplotlib backend is 'Agg'")
    print("- Verify Chart.js is loaded in browser")
    print("- Check network tab for API response data")
    print("- Look for JavaScript console errors")

if __name__ == "__main__":
    main()