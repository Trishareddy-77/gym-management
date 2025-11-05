<?php
// 🧠 Database connection
$servername = "localhost";  // Change only if using a remote DB
$username = "root";         // Default username for XAMPP
$password = "2125";             // Default password for XAMPP is empty
$dbname = "gym_management"; // Make sure this matches your DB name

// Create connection
$conn = new mysqli($servername, $username, $password, $dbname);

// Check connection
if ($conn->connect_error) {
    die("<h3 style='color:red;'>Database Connection Failed: " . $conn->connect_error . "</h3>");
}

// 📝 Get form data
$full_name = $_POST['full_name'];
$gender = $_POST['gender'];
$age = $_POST['age'];
$contact_number = $_POST['contact_number'];
$email = $_POST['email'];
$address = $_POST['address'];

// 🧩 Insert Query
$sql = "INSERT INTO members (full_name, gender, age, contact_number, email, address)
        VALUES ('$full_name', '$gender', '$age', '$contact_number', '$email', '$address')";

if ($conn->query($sql) === TRUE) {
    echo "<h2 style='color:green;'>✅ Member Added Successfully!</h2>";
    echo "<p><a href='members.html'>Back to Form</a></p>";
} else {
    echo "<h3 style='color:red;'>❌ Error: " . $conn->error . "</h3>";
}

$conn->close();
?>
