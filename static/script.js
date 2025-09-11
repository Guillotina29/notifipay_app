async function toggleNotificaciones() {
    const res = await fetch("/toggle_notificaciones/", { method: "POST" });
    const data = await res.json();
    alert(data.status);
}

async function enviarPrueba() {
    const res = await fetch("/enviar_a_mi_numero/");
    const data = await res.json();
    alert(data.status);
}

document.getElementById("formRecordatorio").addEventListener("submit", async (e) => {
    e.preventDefault();
    const numero = document.getElementById("numero").value;
    const fecha = document.getElementById("fecha").value;
    const mensaje = document.getElementById("mensaje").value;

    const res = await fetch("/recordatorio/", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ numero, fecha, mensaje })
    });

    const data = await res.json();
    alert(data.status);
    listarRecordatorios();
});

async function listarRecordatorios() {
    const res = await fetch("/listar_recordatorios/");
    const data = await res.json();
    const lista = document.getElementById("listaRecordatorios");
    lista.innerHTML = "";
    data.recordatorios_programados.forEach(r => {
        const li = document.createElement("li");
        li.textContent = `${r.mensaje} → ${r.numero} (${r.fecha})`;
        lista.appendChild(li);
    });
}

listarRecordatorios();
