
import streamlit as st
import pandas as pd
import os

# SAHULAT BOOKING COST ESTIMATOR

st.set_page_config(
    page_title="Sahulat Booking Estimator",
    page_icon="🏠",
    layout="centered"
)

# Sample service prices in PKR
service_prices = {
    "Home Cleaning": 800,
    "Plumbing": 1500,
    "Electrician": 1200,
    "Tutoring": 1000
}

file_name = "bookings.csv"

columns = [
    "Customer", "Service", "Area",
    "Quantity", "Subtotal",
    "Cancellation Fee", "Total"
]


# Calculate booking cost
def calculate_cost(service, quantity, late_cancel):

    if service not in service_prices:
        raise ValueError("Invalid service")

    if quantity <= 0:
        raise ValueError("Quantity must be positive")

    subtotal = service_prices[service] * quantity

    fee = subtotal * 0.20 if late_cancel else 0

    total = subtotal + fee

    return subtotal, fee, total


# Load bookings from CSV
def load_bookings():

    if not os.path.exists(file_name):
        return pd.DataFrame(columns=columns)

    try:
        data = pd.read_csv(file_name)

        if list(data.columns) != columns:
            st.error("CSV file format is incorrect.")
            return pd.DataFrame(columns=columns)

        return data

    except (OSError, ValueError, pd.errors.ParserError):
        st.error("Unable to read booking file.")
        return pd.DataFrame(columns=columns)


# Save booking in CSV
def save_booking(booking):

    try:
        data = load_bookings()

        new_booking = pd.DataFrame([booking])

        data = pd.concat(
            [data, new_booking],
            ignore_index=True
        )

        data.to_csv(file_name, index=False)

        return True

    except (OSError, ValueError, pd.errors.ParserError):
        st.error("Unable to save booking.")
        return False


# Website heading
st.title("🏠 Sahulat")
st.subheader("Smart Booking Cost Estimator")

st.write(
    "Book everyday services and calculate "
    "your estimated cost easily!"
)

st.info("All prices are sample estimates in PKR.")

st.divider()


# Booking section
st.header("📝 Add a Booking")

with st.form("booking_form"):

    name = st.text_input("Customer Name")

    service = st.selectbox(
        "Select Service",
        list(service_prices.keys())
    )

    area = st.text_input("Area / City")

    quantity = st.number_input(
        "Hours or Number of Jobs",
        min_value=1,
        max_value=20,
        value=1
    )

    late_cancel = st.checkbox(
        "Late cancellation within 24 hours?"
    )

    submit = st.form_submit_button("Calculate & Save")


    if submit:

        if not name.strip() or not area.strip():

            st.error("Please enter your name and area.")

        else:

            try:

                subtotal, fee, total = calculate_cost(
                    service, quantity, late_cancel
                )

                booking = {
                    "Customer": name.strip(),
                    "Service": service,
                    "Area": area.strip(),
                    "Quantity": quantity,
                    "Subtotal": subtotal,
                    "Cancellation Fee": fee,
                    "Total": total
                }

                if save_booking(booking):

                    st.success("Booking saved successfully!")

                    st.write("Service:", service)
                    st.write("Subtotal:", f"PKR {subtotal:,.0f}")
                    st.write("Cancellation Fee:", f"PKR {fee:,.0f}")

                    st.success(f"Total Amount: PKR {total:,.0f}")

            except ValueError as error:

                st.error(str(error))


# Previous bookings
st.divider()

st.header("📋 Previous Bookings")

data = load_bookings()

if not data.empty:

    st.dataframe(data, use_container_width=True)

    st.subheader("Booking Summary")

    col1, col2 = st.columns(2)

    col1.metric("Total Bookings", len(data))

    col2.metric(
        "Total Amount",
        f"PKR {data['Total'].sum():,.0f}"
    )

else:

    st.info("No bookings available yet.")


# Download bookings
if not data.empty:

    csv = data.to_csv(index=False).encode("utf-8")

    st.download_button(
        "Download Bookings CSV",
        data=csv,
        file_name="bookings.csv",
        mime="text/csv"
    )


st.divider()

st.caption("Sahulat | Making everyday services easier 🇵🇰")
