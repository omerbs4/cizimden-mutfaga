// GitHub Pages sitesi /cizimden-mutfaga/ altında açılır; yerelde kök adres kullanılır.
export default ({ command }) => ({ base: command === 'build' ? '/cizimden-mutfaga/' : '/' });
