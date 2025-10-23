from flask import Flask, request, jsonify
from flask_cors import CORS
import razorpay
from configcheck import RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET

app = Flask(__name__)
CORS(app)  # Allow cross-origin requests from any frontend

# Initialize Razorpay client
client = razorpay.Client(auth=(RAZORPAY_KEY_ID, RAZORPAY_KEY_SECRET))

# Coupon codes (percentage discounts)
COUPONS = {
    "FIRST50": 50,
    "STUDENT10": 10,
    "EARLY20": 20
}

# Allowed ticket amounts
ALLOWED_AMOUNTS = [999, 1499, 1999]


# ---------------------------
# Create Razorpay Order
# ---------------------------
@app.route("/create-order", methods=["POST"])
def create_order():
    data = request.json
    amount = data.get("amount")        # amount in INR
    coupon = data.get("coupon")        # optional coupon code

    # Validate amount
    if amount not in ALLOWED_AMOUNTS:
        return jsonify({"error": "Invalid amount selected"}), 400

    # Apply coupon if valid
    if coupon and coupon.upper() in COUPONS:
        discount = COUPONS[coupon.upper()]
        amount = int(amount * (1 - discount / 100))

    amount_in_paise = amount * 100  # Razorpay expects amount in paise

    # Create Razorpay order
    order = client.order.create({
        "amount": amount_in_paise,
        "currency": "INR",
        "payment_capture": 1
    })

    return jsonify({
        "success": True,
        "order_id": order["id"],
        "amount": amount_in_paise,
        "key_id": RAZORPAY_KEY_ID
    })


# ---------------------------
# Verify Razorpay Payment
# ---------------------------
@app.route("/verify-payment", methods=["POST"])
def verify_payment():
    data = request.json
    try:
        client.utility.verify_payment_signature({
            "razorpay_order_id": data["razorpay_order_id"],
            "razorpay_payment_id": data["razorpay_payment_id"],
            "razorpay_signature": data["razorpay_signature"]
        })
        # You can save successful payment info to DB here
        return jsonify({"success": True, "message": "Payment verified successfully!"})
    except razorpay.errors.SignatureVerificationError:
        return jsonify({"success": False, "message": "Payment verification failed!"}), 400


# ---------------------------
# Health check
# ---------------------------
@app.route("/")
def home():
    return jsonify({"message": "Razorpay Flask backend running 🚀"})


if __name__ == "__main__":
    app.run(debug=True)
