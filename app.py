from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import db, Order, Customer
from lovable_crm import LovableCRM
import json
from datetime import datetime
import os
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-secret-key-here')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///orders.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize extensions
db.init_app(app)

# Initialize Lovable CRM
lovable_crm = LovableCRM(
    lovable_api_key=os.getenv('LOVABLE_API_KEY'),
    lovable_bot_url=os.getenv('LOVABLE_BOT_URL')
)

# Create some sample data for demonstration
def create_sample_data():
    if Order.query.count() == 0:
        sample_orders = [
            Order(
                customer_name="John Doe",
                customer_phone="+1234567890",
                customer_email="john@example.com",
                platform="whatsapp",
                product_details="Blue T-Shirt - Size L",
                quantity=2,
                total_amount=49.98,
                status="pending"
            ),
            Order(
                customer_name="Jane Smith",
                customer_phone="+0987654321",
                customer_email="jane@example.com",
                platform="instagram",
                product_details="Black Jeans - Size 32",
                quantity=1,
                total_amount=59.99,
                status="confirmed"
            ),
            Order(
                customer_name="Mike Johnson",
                customer_phone="+1122334455",
                customer_email="mike@example.com",
                platform="whatsapp",
                product_details="Running Shoes - Size 10",
                quantity=1,
                total_amount=89.99,
                status="shipped"
            )
        ]
        
        for order in sample_orders:
            initial_message = {
                'timestamp': datetime.utcnow().isoformat(),
                'sender': 'system',
                'message': 'Order created'
            }
            order.conversation_history = json.dumps([initial_message])
            db.session.add(order)
        
        db.session.commit()

@app.route('/')
def dashboard():
    # Get dashboard statistics
    total_orders = Order.query.count()
    pending_orders = Order.query.filter_by(status='pending').count()
    confirmed_orders = Order.query.filter_by(status='confirmed').count()
    shipped_orders = Order.query.filter_by(status='shipped').count()
    total_customers = Customer.query.count()
    
    # Recent orders
    recent_orders = Order.query.order_by(Order.order_date.desc()).limit(10).all()
    
    return render_template('dashboard.html',
                         total_orders=total_orders,
                         pending_orders=pending_orders,
                         confirmed_orders=confirmed_orders,
                         shipped_orders=shipped_orders,
                         total_customers=total_customers,
                         recent_orders=recent_orders)

@app.route('/orders')
def orders():
    status_filter = request.args.get('status', 'all')
    
    if status_filter == 'all':
        orders = Order.query.order_by(Order.order_date.desc()).all()
    else:
        orders = Order.query.filter_by(status=status_filter).order_by(Order.order_date.desc()).all()
    
    return render_template('orders.html', orders=orders, current_filter=status_filter)

@app.route('/order/<int:order_id>')
def order_detail(order_id):
    order = Order.query.get_or_404(order_id)
    conversation = json.loads(order.conversation_history) if order.conversation_history else []
    return render_template('order_detail.html', order=order, conversation=conversation)

@app.route('/api/orders', methods=['POST'])
def create_order():
    data = request.json
    
    # Create new order
    new_order = Order(
        customer_name=data['customer_name'],
        customer_phone=data.get('customer_phone'),
        customer_email=data.get('customer_email'),
        platform=data.get('platform', 'unknown'),
        product_details=data['product_details'],
        quantity=data.get('quantity', 1),
        total_amount=data['total_amount'],
        status='pending'
    )
    
    # Initialize conversation history
    initial_message = {
        'timestamp': datetime.utcnow().isoformat(),
        'sender': 'system',
        'message': 'Order created'
    }
    new_order.conversation_history = json.dumps([initial_message])
    
    db.session.add(new_order)
    db.session.commit()
    
    return jsonify(new_order.to_dict()), 201

@app.route('/api/orders/<int:order_id>/status', methods=['PUT'])
def update_order_status(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.json
    
    order.status = data['status']
    order.last_updated = datetime.utcnow()
    
    # Add status update to conversation history
    conversation = json.loads(order.conversation_history) if order.conversation_history else []
    conversation.append({
        'timestamp': datetime.utcnow().isoformat(),
        'sender': 'system',
        'message': f'Order status updated to: {data["status"]}'
    })
    order.conversation_history = json.dumps(conversation)
    
    db.session.commit()
    
    return jsonify({'status': 'success', 'order': order.to_dict()})

@app.route('/api/orders/<int:order_id>/message', methods=['POST'])
def send_message(order_id):
    order = Order.query.get_or_404(order_id)
    data = request.json
    
    # Generate response using Lovable bot
    conversation_history = json.loads(order.conversation_history) if order.conversation_history else []
    
    customer_context = {
        'order_id': order.id,
        'customer_name': order.customer_name,
        'product_details': order.product_details,
        'order_status': order.status,
        'platform': order.platform
    }
    
    # Get response from Lovable bot
    bot_response = lovable_crm.send_to_lovable_bot(
        customer_message=data.get('message', ''),
        customer_context=customer_context,
        conversation_history=conversation_history
    )
    
    # Update conversation history
    conversation_history.extend([
        {
            'timestamp': datetime.utcnow().isoformat(),
            'sender': 'customer',
            'message': data.get('message', '')
        },
        {
            'timestamp': datetime.utcnow().isoformat(),
            'sender': 'assistant', 
            'message': bot_response,
            'lovable_bot': True
        }
    ])
    
    order.conversation_history = json.dumps(conversation_history)
    order.last_updated = datetime.utcnow()
    
    # Send message via platform simulation
    if order.platform and order.customer_phone:
        lovable_crm.send_message(order.platform, order.customer_phone, bot_response)
    
    db.session.commit()
    
    return jsonify({
        'status': 'success',
        'response': bot_response,
        'conversation': conversation_history,
        'lovable_bot': True
    })

# ADD THIS NEW DELETE ROUTE
@app.route('/api/orders/<int:order_id>', methods=['DELETE'])
def delete_order(order_id):
    order = Order.query.get_or_404(order_id)
    
    # Delete the order
    db.session.delete(order)
    db.session.commit()
    
    return jsonify({
        'status': 'success', 
        'message': f'Order #{order_id} has been deleted successfully'
    })

@app.route('/customers')
def customers():
    customers = Customer.query.order_by(Customer.total_spent.desc()).all()
    return render_template('customers.html', customers=customers)

@app.route('/add-order', methods=['GET', 'POST'])
def add_order():
    if request.method == 'POST':
        # Create new order from form data
        new_order = Order(
            customer_name=request.form['customer_name'],
            customer_phone=request.form.get('customer_phone'),
            customer_email=request.form.get('customer_email'),
            platform=request.form.get('platform', 'website'),
            product_details=request.form['product_details'],
            quantity=int(request.form.get('quantity', 1)),
            total_amount=float(request.form['total_amount']),
            status='pending'
        )
        
        initial_message = {
            'timestamp': datetime.utcnow().isoformat(),
            'sender': 'system',
            'message': 'Order created via dashboard'
        }
        new_order.conversation_history = json.dumps([initial_message])
        
        db.session.add(new_order)
        db.session.commit()
        
        return redirect(url_for('orders'))
    
    return render_template('add_order.html')

# API endpoints for data
@app.route('/api/analytics/orders-by-status')
def orders_by_status():
    status_counts = db.session.query(
        Order.status, 
        db.func.count(Order.id)
    ).group_by(Order.status).all()
    
    return jsonify(dict(status_counts))

@app.route('/api/analytics/orders-by-platform')
def orders_by_platform():
    platform_counts = db.session.query(
        Order.platform, 
        db.func.count(Order.id)
    ).group_by(Order.platform).all()
    
    return jsonify(dict(platform_counts))

@app.route('/api/test-ai', methods=['POST'])
def test_ai():
    data = request.json
    response = lovable_crm.send_to_lovable_bot(data.get('message', ''))
    return jsonify({'response': response})

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        create_sample_data()
    app.run(debug=True, port=5000)