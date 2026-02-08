let conversationState = 'get_name';
let patientData = {};

document.getElementById('sendButton').addEventListener('click', processInput);
document.getElementById('userInput').addEventListener('keypress', function(e) {
    if (e.key === 'Enter') processInput();
});

function processInput() {
    const input = document.getElementById('userInput').value.trim();
    if (!input) return;
    
    addMessage(input, 'user');
    document.getElementById('userInput').value = '';
    
    switch(conversationState) {
        case 'get_name':
            getName(input);
            break;
        case 'get_dob':
            getDob(input);
            break;
        case 'select_doctor':
            selectDoctor(input);
            break;
        case 'select_location':
            selectLocation(input);
            break;
        case 'select_date':
            selectDate(input);
            break;
        case 'select_time':
            selectTime(input);
            break;
        case 'get_email':
            getEmail(input);
            break;
        case 'get_phone':
            getPhone(input);
            break;
        case 'confirm_booking':
            confirmBooking(input);
            break;
        case 'ask_another_booking':  // ADD THIS NEW CASE
            askAnotherBooking(input);
            break;
    }
}

function getName(name) {
    patientData.name = name;
    addMessage(`Nice to meet you, ${name}! What's your date of birth (YYYY-MM-DD)?`, 'bot');
    conversationState = 'get_dob';
}

function getDob(dob) {
    patientData.dob = dob;
    
    addMessage(`Thank you! Checking if you're an existing patient...`, 'bot');
    
    // Check if patient exists
    fetch('/api/start_conversation', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            name: patientData.name,
            dob: patientData.dob
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessage(data.error, 'bot');
        } else {
            addMessage(data.message, 'bot');
            
            if (data.is_new) {
                patientData.patient_type = 'new';
                addMessage("I see you're a new patient. Let's schedule your first appointment!", 'bot');
            } else {
                patientData.patient_type = 'returning';
                patientData.email = data.patient.email;
                patientData.phone = data.patient.phone;
                addMessage("Welcome back! I have your information on file.", 'bot');
            }
            
            showDoctorSelection();
        }
    })
    .catch(error => {
        addMessage('Sorry, there was an error. Please try again.', 'bot');
        console.error('Error:', error);
    });
}

function showDoctorSelection() {
    addMessage('Which doctor would you like to see?', 'bot');
    
    fetch('/api/doctors')
    .then(response => response.json())
    .then(doctors => {
        doctors.forEach(doctor => {
            addMessage(`- ${doctor}`, 'bot');
        });
        addMessage('Please type the name of the doctor you want to see.', 'bot');
        conversationState = 'select_doctor';
    })
    .catch(error => {
        addMessage('Sorry, there was an error loading doctors. Please try again.', 'bot');
        console.error('Error:', error);
    });
}

function selectDoctor(doctor) {
    patientData.doctor = doctor;
    addMessage(`You selected: ${doctor}. Now please select a location:`, 'bot');
    
    fetch('/api/locations')
    .then(response => response.json())
    .then(locations => {
        locations.forEach(location => {
            addMessage(`- ${location}`, 'bot');
        });
        addMessage('Please type the location you prefer.', 'bot');
        conversationState = 'select_location';
    })
    .catch(error => {
        addMessage('Sorry, there was an error loading locations. Please try again.', 'bot');
        console.error('Error:', error);
    });
}

function selectLocation(location) {
    patientData.location = location;
    patientData.doctor_location = `${patientData.doctor} - ${patientData.location}`;
    
    addMessage(`You selected: ${location}. Checking availability...`, 'bot');
    
    fetch('/api/select_doctor', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            doctor: patientData.doctor,
            location: patientData.location
        })
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessage(data.error, 'bot');
        } else {
            addMessage(data.message, 'bot');
            
            // Show available dates
            const dates = Object.keys(data.availability);
            dates.forEach(date => {
                const dateElement = document.createElement('div');
                dateElement.className = 'availability-date';
                dateElement.textContent = date;
                dateElement.onclick = () => selectDate(date);
                addMessageElement(dateElement, 'bot');
            });
            
            addMessage('Please select a date from the options above.', 'bot');
            conversationState = 'select_date';
        }
    })
    .catch(error => {
        addMessage('Sorry, there was an error loading availability. Please try again.', 'bot');
        console.error('Error:', error);
    });
}

function selectDate(date) {
    patientData.appointment_date = date;
    
    addMessage(`You selected: ${date}. Here are the available times:`, 'bot');
    
    // For simplicity, just show some times
    const times = ['09:00', '10:30', '14:00', '15:30'];
    times.forEach(time => {
        const timeElement = document.createElement('div');
        timeElement.className = 'availability-date';
        timeElement.textContent = time;
        timeElement.onclick = () => selectTime(time);
        addMessageElement(timeElement, 'bot');
    });
    
    addMessage('Please select a time from the options above.', 'bot');
    conversationState = 'select_time';
}

function selectTime(time) {
    patientData.appointment_time = time;
    
    addMessage(`Great! You've selected ${time}.`, 'bot');
    
    if (patientData.patient_type === 'returning' && patientData.email && patientData.phone) {
        addMessage(`I have your contact information on file. Should I book your appointment? (yes/no)`, 'bot');
        conversationState = 'confirm_booking';
    } else {
        addMessage('What is your email address?', 'bot');
        conversationState = 'get_email';
    }
}


function getEmail(email) {
    patientData.email = email;
    addMessage('What is your phone number?', 'bot');
    conversationState = 'get_phone';
}

function getPhone(phone) {
    patientData.phone = phone;
    
    // Show booking form for insurance info if new patient
    if (patientData.patient_type === 'new') {
        addMessage('Please complete your insurance information:', 'bot');
        document.getElementById('bookingForm').style.display = 'block';
    } else {
        completeBooking();
    }
}

function completeBooking() {
    // Get insurance info if new patient
    if (patientData.patient_type === 'new') {
        patientData.insurance_carrier = document.getElementById('insuranceCarrier').value;
        patientData.member_id = document.getElementById('memberId').value;
        patientData.group_number = document.getElementById('groupNumber').value;
    }
    
    addMessage('Booking your appointment...', 'bot');
    
    fetch('/api/complete_booking', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(patientData)
    })
    .then(response => response.json())
    .then(data => {
        if (data.error) {
            addMessage(data.error, 'bot');
        } else {
            addMessage(data.message, 'bot');
            document.getElementById('bookingForm').style.display = 'none';
            
            // Store appointment details for congratulations page
            const appointmentDetails = {
                doctor: patientData.doctor,
                location: patientData.location,
                date: patientData.appointment_date,
                time: patientData.appointment_time
            };
            sessionStorage.setItem('lastAppointment', JSON.stringify(appointmentDetails));
            
            // Redirect to congratulations page
            window.location.href = '/congratulations';
        }
    })
    .catch(error => {
        addMessage('Sorry, there was an error completing your booking. Please try again.', 'bot');
        console.error('Error:', error);
    });
}

function askAnotherBooking(input) {
    if (input.toLowerCase() === 'yes' || input.toLowerCase() === 'y') {
        // Reset for new conversation
        patientData = {};
        conversationState = 'get_name';
        addMessage('Great! Let\'s book another appointment.', 'bot');
        addMessage('What\'s your full name?', 'bot');
    } else if (input.toLowerCase() === 'no' || input.toLowerCase() === 'n') {
        addMessage('Thank you for using our appointment scheduling system!', 'bot');
        addMessage('Have a great day! 👋', 'bot');
        conversationState = 'end';
    } else {
        addMessage('Please respond with "yes" or "no". Would you like to book another appointment?', 'bot');
    }
}

function addMessage(text, type) {
    const chatContainer = document.getElementById('chatContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    messageDiv.textContent = text;
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function addMessageElement(element, type) {
    const chatContainer = document.getElementById('chatContainer');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${type}-message`;
    messageDiv.appendChild(element);
    chatContainer.appendChild(messageDiv);
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

function confirmBooking(input) {
    if (input.toLowerCase() === 'yes' || input.toLowerCase() === 'y') {
        completeBooking();
    } else if (input.toLowerCase() === 'no' || input.toLowerCase() === 'n') {
        addMessage('Okay, I won\'t book the appointment. Would you like to start over?', 'bot');
        conversationState = 'get_name';
        patientData = {};
        addMessage('What\'s your full name?', 'bot');
    } else {
        addMessage('Please respond with "yes" or "no". Should I book your appointment?', 'bot');
    }
}
