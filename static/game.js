async function loadGame() {
    const response = await fetch("/api/status");
    const data = await response.json();
    console.log("وضعیت بازی:", data);
}

loadGame();
