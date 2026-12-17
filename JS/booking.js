
const bookingForm = document.getElementById("bookingForm");

const serviceSelect = document.getElementById("service");
const stylistSelect = document.getElementById("stylist");
const appointmentDate = document.getElementById("appointmentDate");
const appointmentTime = document.getElementById("appointmentTime");

const serviceDetails = document.getElementById("serviceDetails");
const availabilityMessage = document.getElementById("availabilityMessage");
const bookingMessage = document.getElementById("bookingMessage");
const bookingSubmit = document.getElementById("bookingSubmit");


// ---------------------------------
// SET MINIMUM APPOINTMENT DATE
// ---------------------------------

const today = new Date();

const localToday = new Date(
    today.getTime() - today.getTimezoneOffset() * 60000
).toISOString().split("T")[0];

appointmentDate.min = localToday;


// ---------------------------------
// DISPLAY SERVICE PRICE AND DURATION
// ---------------------------------

serviceSelect.addEventListener("change", function () {

    const selectedOption =
        serviceSelect.options[serviceSelect.selectedIndex];

    const price = Number(selectedOption.dataset.price);
    const duration = selectedOption.dataset.duration;

    if (serviceSelect.value) {

        serviceDetails.textContent =
            `Estimated price: KES ${price.toLocaleString()} | ` +
            `Duration: ${duration} minutes`;

    } else {

        serviceDetails.textContent = "";

    }

    loadAvailableTimes();

});


// ---------------------------------
// FETCH AVAILABLE APPOINTMENT TIMES
// ---------------------------------

async function loadAvailableTimes() {

    appointmentTime.innerHTML =
        '<option value="">Loading available times...</option>';

    appointmentTime.disabled = true;

    if (!serviceSelect.value || !appointmentDate.value) {

        appointmentTime.innerHTML =
            '<option value="">Select a service and date first</option>';

        availabilityMessage.textContent =
            "Choose a service and date to see available times.";

        return;
    }

    availabilityMessage.textContent =
        "Checking appointment availability...";

    const params = new URLSearchParams({

        date: appointmentDate.value,
        service_id: serviceSelect.value,
        stylist_id: stylistSelect.value

    });

    try {

        const response = await fetch(`/api/availability?${params}`);

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Could not check availability.");
        }

        appointmentTime.innerHTML =
            '<option value="">Choose an available time</option>';

        if (result.available_times.length === 0) {

            appointmentTime.innerHTML =
                '<option value="">No available times</option>';

            availabilityMessage.textContent = result.message;

            return;
        }

        result.available_times.forEach(function (slot) {

            const option = document.createElement("option");

            option.value = slot.value;
            option.textContent = slot.label;

            appointmentTime.appendChild(option);

        });

        appointmentTime.disabled = false;

        availabilityMessage.textContent =
            `${result.available_times.length} available appointment times found.`;

    } catch (error) {

        appointmentTime.innerHTML =
            '<option value="">Availability unavailable</option>';

        availabilityMessage.textContent = error.message;

    }

}


// Reload availability when date or stylist changes.

appointmentDate.addEventListener("change", loadAvailableTimes);

stylistSelect.addEventListener("change", loadAvailableTimes);


// ---------------------------------
// SUBMIT APPOINTMENT
// ---------------------------------

bookingForm.addEventListener("submit", async function (event) {

    event.preventDefault();

    if (!bookingForm.checkValidity()) {
        bookingForm.reportValidity();
        return;
    }

    if (appointmentTime.disabled || !appointmentTime.value) {

        bookingMessage.textContent =
            "Please select an available appointment time.";

        return;
    }

    bookingSubmit.disabled = true;
    bookingSubmit.textContent = "Saving Appointment...";

    bookingMessage.textContent = "Processing your booking...";

    const bookingData = {

        customerName:
            document.getElementById("customerName").value.trim(),

        customerEmail:
            document.getElementById("customerEmail").value.trim(),

        customerPhone:
            document.getElementById("customerPhone").value.trim(),

        service_id: serviceSelect.value,

        stylist_id: stylistSelect.value,

        appointmentDate: appointmentDate.value,

        appointmentTime: appointmentTime.value,

        notes: document.getElementById("notes").value.trim()

    };


    try {

        const response = await fetch("/api/bookings", {

            method: "POST",

            headers: {
                "Content-Type": "application/json"
            },

            body: JSON.stringify(bookingData)

        });


        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.error || "Booking failed.");
        }


        bookingMessage.textContent =
            `Thank you, ${bookingData.customerName}! ` +
            `Your LUXE SALON appointment has been saved. ` +
            `Your appointment reference is #${result.appointment_id}.`;

        bookingMessage.style.color = "#A8B69A";


        // Reset the form after successful booking.
        bookingForm.reset();

        serviceDetails.textContent = "";

        appointmentDate.min = localToday;

        appointmentTime.innerHTML =
            '<option value="">Select a service and date first</option>';

        appointmentTime.disabled = true;

        availabilityMessage.textContent =
            "Choose a service and date to see available times.";


    } catch (error) {

        bookingMessage.textContent = error.message;

        bookingMessage.style.color = "#F0E2CA";

    } finally {

        bookingSubmit.disabled = false;

        bookingSubmit.textContent = "Confirm Appointment";

    }

});
