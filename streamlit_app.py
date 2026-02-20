import sys

try:
  import streamlit as st
  import streamlit.components.v1 as components
except ModuleNotFoundError:
  print("\n[ERROR] Modul 'streamlit' tidak ditemukan pada interpreter yang sedang dipakai.\n")
  print("Gunakan environment khusus yang sudah dibuat:")
  print("  cd /Users/yohaneskurniawan")
  print("  source .venv-freefall/bin/activate")
  print("  streamlit run \"streamlit HUKUM OHM.py\"\n")
  print("Atau tanpa activate:")
  print("  /Users/yohaneskurniawan/.venv-freefall/bin/python -m streamlit run \"/Users/yohaneskurniawan/streamlit HUKUM OHM.py\"\n")
  sys.exit(1)

import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Virtual Lab Fisika - Jatuh Bebas", layout="wide")

st.title("🧪 Virtual Physics Lab: Free Fall")
st.write("Eksplorasi gerak jatuh bebas dengan mengatur tinggi awal, gravitasi, dan hambatan udara.")

st.sidebar.header("Panel Kontrol")
height0 = st.sidebar.slider("Tinggi awal (m)", 1.0, 200.0, 50.0, 1.0)
gravity = st.sidebar.slider("Percepatan gravitasi (m/s²)", 1.0, 15.0, 9.81, 0.01)
dt = st.sidebar.slider("Resolusi waktu (s)", 0.005, 0.1, 0.02, 0.005)

use_drag = st.sidebar.toggle("Aktifkan hambatan udara", value=True)
mass = st.sidebar.slider("Massa benda (kg)", 0.1, 20.0, 1.0, 0.1)
if use_drag:
    drag_coeff = st.sidebar.slider("Koefisien hambat (k)", 0.0, 1.0, 0.12, 0.01)
else:
    drag_coeff = 0.0

st.sidebar.markdown("---")
st.sidebar.caption("Tip: bandingkan hasil saat hambatan udara ON dan OFF.")


def simulate_free_fall(h0: float, g: float, step: float, m: float, k: float):
    times = [0.0]
    heights = [h0]
    velocities = [0.0]
    accels = [-g]

    t = 0.0
    h = h0
    v = 0.0

    max_iter = 20000
    for _ in range(max_iter):
        if h <= 0:
            break

        a = -g - (k / m) * v * abs(v)
        v = v + a * step
        h = h + v * step
        t = t + step

        if h < 0:
            h = 0.0

        times.append(t)
        heights.append(h)
        velocities.append(v)
        accels.append(a)

    return np.array(times), np.array(heights), np.array(velocities), np.array(accels)


# Simulasi utama
sim_t, sim_h, sim_v, sim_a = simulate_free_fall(height0, gravity, dt, mass, drag_coeff)
impact_time = float(sim_t[-1])
impact_speed = float(abs(sim_v[-1]))
max_speed = float(np.max(np.abs(sim_v)))

# Simulasi pembanding tanpa hambatan
ref_t, ref_h, ref_v, ref_a = simulate_free_fall(height0, gravity, dt, mass, 0.0)

c1, c2, c3 = st.columns(3)
c1.metric("Waktu mencapai tanah", f"{impact_time:.2f} s")
c2.metric("Kecepatan saat menyentuh tanah", f"{impact_speed:.2f} m/s")
c3.metric("Kecepatan maksimum", f"{max_speed:.2f} m/s")

st.divider()

left, right = st.columns([1.15, 1])

with left:
    st.subheader("Animasi Jatuh Bebas")

    anim_html = f"""
    <!doctype html>
    <html>
    <head>
      <meta charset=\"utf-8\"/>
      <style>
        html, body {{ margin: 0; background: #0f172a; }}
        .wrap {{ width: 100%; height: 430px; position: relative; overflow: hidden; border-radius: 12px; }}
        #world {{ width: 100%; height: 100%; display: block; }}
        .hud {{
          position: absolute; top: 12px; left: 12px; color: white;
          font-family: Arial, sans-serif; font-size: 12px;
          background: rgba(0,0,0,.35); padding: 8px 10px; border-radius: 8px;
          line-height: 1.4;
        }}
      </style>
    </head>
    <body>
      <div class=\"wrap\">
        <canvas id=\"world\"></canvas>
        <div class=\"hud\">
          <div><b>Free Fall Lab</b></div>
          <div>h0 = {height0:.1f} m</div>
          <div>g = {gravity:.2f} m/s²</div>
          <div>drag k = {drag_coeff:.2f}</div>
        </div>
      </div>

      <script>
        const canvas = document.getElementById('world');
        const ctx = canvas.getContext('2d');

        const h0 = {height0:.6f};
        const total = {max(impact_time, 0.1):.6f};

        function resize() {{
          canvas.width = canvas.clientWidth;
          canvas.height = canvas.clientHeight;
        }}
        resize();
        window.addEventListener('resize', resize);

        const start = performance.now();

        function draw(tNow) {{
          const elapsed = (tNow - start) / 1000;
          const tt = Math.min(elapsed, total);

          const p = tt / total;
          const yWorld = h0 * (1 - p);

          const W = canvas.width;
          const H = canvas.height;

          ctx.clearRect(0, 0, W, H);

          const bg = ctx.createLinearGradient(0, 0, 0, H);
          bg.addColorStop(0, '#0f172a');
          bg.addColorStop(1, '#1e293b');
          ctx.fillStyle = bg;
          ctx.fillRect(0, 0, W, H);

          const groundY = H - 44;
          ctx.fillStyle = '#334155';
          ctx.fillRect(0, groundY, W, 44);

          const topY = 28;
          const track = groundY - topY;
          const ballY = topY + (1 - (yWorld / h0)) * track;

          ctx.strokeStyle = 'rgba(148,163,184,0.5)';
          ctx.lineWidth = 2;
          ctx.beginPath();
          ctx.moveTo(W * 0.5, topY);
          ctx.lineTo(W * 0.5, groundY);
          ctx.stroke();

          ctx.beginPath();
          ctx.fillStyle = '#38bdf8';
          ctx.arc(W * 0.5, ballY, 16, 0, Math.PI * 2);
          ctx.fill();

          ctx.fillStyle = '#e2e8f0';
          ctx.font = '12px Arial';
          ctx.fillText('t = ' + tt.toFixed(2) + ' s', 14, H - 18);
          ctx.fillText('h = ' + yWorld.toFixed(2) + ' m', W - 100, H - 18);

          if (elapsed < total) requestAnimationFrame(draw);
        }}

        requestAnimationFrame(draw);
      </script>
    </body>
    </html>
    """

    components.html(anim_html, height=430)

with right:
    st.subheader("Data Eksperimen")

    sample_count = min(12, len(sim_t))
    idx = np.linspace(0, len(sim_t) - 1, sample_count, dtype=int)

    table_data = {
        "Waktu (s)": np.round(sim_t[idx], 3),
        "Ketinggian (m)": np.round(sim_h[idx], 3),
        "Kecepatan (m/s)": np.round(sim_v[idx], 3),
        "Percepatan (m/s²)": np.round(sim_a[idx], 3),
    }
    st.dataframe(table_data, use_container_width=True, hide_index=True)

    st.info(
        "Catatan: tanpa hambatan udara, percepatan konstan = -g. "
        "Dengan hambatan udara, besar percepatan mengecil saat kecepatan bertambah."
    )

st.divider()

chart_col1, chart_col2 = st.columns(2)

with chart_col1:
    st.subheader("Grafik Ketinggian vs Waktu")
    fig_h, ax_h = plt.subplots()
    ax_h.plot(ref_t, ref_h, label="Tanpa hambatan", linestyle="--")
    ax_h.plot(sim_t, sim_h, label="Dengan hambatan" if use_drag else "Simulasi saat ini")
    ax_h.set_xlabel("Waktu (s)")
    ax_h.set_ylabel("Ketinggian (m)")
    ax_h.grid(alpha=0.3)
    ax_h.legend()
    st.pyplot(fig_h)

with chart_col2:
    st.subheader("Grafik Kecepatan vs Waktu")
    fig_v, ax_v = plt.subplots()
    ax_v.plot(ref_t, ref_v, label="Tanpa hambatan", linestyle="--")
    ax_v.plot(sim_t, sim_v, label="Dengan hambatan" if use_drag else "Simulasi saat ini")
    ax_v.set_xlabel("Waktu (s)")
    ax_v.set_ylabel("Kecepatan (m/s)")
    ax_v.grid(alpha=0.3)
    ax_v.legend()
    st.pyplot(fig_v)

st.success(
    "Kesimpulan: waktu jatuh dipengaruhi tinggi awal dan gravitasi. "
    "Hambatan udara membuat benda jatuh lebih lambat dan mengurangi kecepatan akhir."
)
