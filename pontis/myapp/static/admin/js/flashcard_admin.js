document.addEventListener("DOMContentLoaded", function () {
    const languageSelect = document.getElementById("id_language");
    const lessonSelect = document.getElementById("id_lesson");

    if (!languageSelect || !lessonSelect) return;

    languageSelect.addEventListener("change", function () {
        const languageId = this.value;

        lessonSelect.innerHTML = "<option value=''>Loading...</option>";

        fetch(`/ajax/load-lessons/?language_id=${languageId}`)
            .then(response => response.json())
            .then(data => {
                lessonSelect.innerHTML = "";

                data.forEach(lesson => {
                    const option = document.createElement("option");
                    option.value = lesson.id;
                    option.textContent = lesson.title;
                    lessonSelect.appendChild(option);
                });
            });
    });
});