// Página de planes: al tocar un correo se ofrece Gmail, Outlook, la app de correo o copiarlo.
// El enlace mailto por sí solo no hace nada si el equipo no tiene una app de correo configurada.
(function () {
    const ventana = document.getElementById('ventana-correo');
    if (!ventana || typeof ventana.showModal !== 'function') return;  // navegador antiguo: queda el mailto

    const ASUNTO = 'Cotización PreVet';
    const CUERPO = 'Hola, quiero cotizar PreVet para mi veterinaria.\n\n' +
        'Nombre de la veterinaria:\nComuna:\nCantidad de veterinarios:\nPlan que me interesa:\nTeléfono de contacto:\n';
    const q = encodeURIComponent;
    let correo = '';

    const enlaces = {
        gmail: c => `https://mail.google.com/mail/?view=cm&fs=1&to=${q(c)}&su=${q(ASUNTO)}&body=${q(CUERPO)}`,
        outlook: c => `https://outlook.live.com/mail/0/deeplink/compose?to=${q(c)}&subject=${q(ASUNTO)}&body=${q(CUERPO)}`,
        app: c => `mailto:${c}?subject=${q(ASUNTO)}&body=${q(CUERPO)}`,
    };

    document.querySelectorAll('a[data-correo]').forEach(a => {
        a.addEventListener('click', e => {
            e.preventDefault();
            correo = a.dataset.correo;
            ventana.querySelector('[data-correo-destino]').textContent = correo;
            ventana.querySelector('[data-nombre-destino]').textContent = a.dataset.nombre || 'PreVet';
            Object.entries(enlaces).forEach(([clave, armar]) => {
                ventana.querySelector(`[data-opcion="${clave}"]`).href = armar(correo);
            });
            ventana.querySelector('[data-copiado]').textContent = '';
            ventana.showModal();
        });
    });

    ventana.querySelector('[data-opcion="copiar"]').addEventListener('click', async () => {
        const aviso = ventana.querySelector('[data-copiado]');
        try {
            await navigator.clipboard.writeText(correo);
            aviso.textContent = `Se copió ${correo}`;
        } catch (err) {
            // Sin permiso para el portapapeles: se copia a la antigua con un campo temporal.
            const campo = document.createElement('textarea');
            campo.value = correo; campo.setAttribute('readonly', ''); campo.style.position = 'fixed'; campo.style.opacity = '0';
            ventana.appendChild(campo); campo.select();
            const ok = document.execCommand && document.execCommand('copy');
            campo.remove();
            aviso.textContent = ok ? `Se copió ${correo}` : `Copia este correo: ${correo}`;
        }
    });

    ventana.querySelectorAll('[data-opcion="gmail"], [data-opcion="outlook"], [data-opcion="app"]')
        .forEach(a => a.addEventListener('click', () => setTimeout(() => ventana.close(), 300)));
    ventana.querySelector('[data-cerrar]').addEventListener('click', () => ventana.close());
    ventana.addEventListener('click', e => {  // clic fuera de la ventana (en el fondo oscuro)
        const r = ventana.getBoundingClientRect();
        if (e.clientX < r.left || e.clientX > r.right || e.clientY < r.top || e.clientY > r.bottom) ventana.close();
    });
})();
