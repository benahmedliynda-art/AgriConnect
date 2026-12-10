// Validation côté navigateur (les formulaires sont ensuite envoyés normalement à Django)
document.querySelectorAll("form[novalidate]").forEach(f => f.addEventListener("submit", e => {
  let ok = true;
  f.querySelectorAll("input[required],textarea[required],select[required]").forEach(i => {
    const m = i.nextElementSibling;
    let msg = "";
    if (!i.value.trim()) msg = "Ce champ est obligatoire.";
    else if (i.type === "email" && !/^\S+@\S+\.\S+$/.test(i.value)) msg = "Adresse e-mail invalide.";
    else if (i.minLength > 0 && i.value.length < i.minLength) msg = "Minimum " + i.minLength + " caractères.";
    if (i.id === "pwd2" && i.value !== f.querySelector("#pwd").value) msg = "Les mots de passe ne correspondent pas.";
    if (m && m.classList.contains("err")) m.textContent = msg;
    if (msg) ok = false;
  });
  if (!ok) e.preventDefault();
}));
// Confirmation avant action sensible
document.querySelectorAll("[data-confirm]").forEach(b => b.addEventListener("click", e => {
  if (!confirm(b.dataset.confirm)) e.preventDefault();
}));
