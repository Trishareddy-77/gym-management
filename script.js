function toggleMenu() {
  const navList = document.querySelector("nav ul");
  navList.classList.toggle("show");
}

document.querySelectorAll(".data-form")?.forEach(form => {
  form.addEventListener("submit", e => {
    e.preventDefault();
    alert("Data saved successfully!");
  });
});
