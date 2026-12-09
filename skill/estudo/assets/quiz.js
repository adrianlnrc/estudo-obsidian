// Generic self-check quiz widget, shared across lessons.
// Markup contract per question:
// <div class="quiz-question" data-answer="value">
//   <p class="quiz-prompt">...</p>
//   <div class="quiz-options">
//     <label><input type="radio" name="qN" value="value"> texto</label>
//     ...
//   </div>
//   <button class="quiz-check">Verificar</button>
//   <div class="quiz-feedback" hidden>
//     <span data-on="correct">Explicação se acertou.</span>
//     <span data-on="incorrect">Explicação se errou.</span>
//   </div>
// </div>

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll(".quiz-question").forEach((question) => {
    const button = question.querySelector(".quiz-check");
    const feedback = question.querySelector(".quiz-feedback");
    const correctAnswer = question.dataset.answer;

    button.addEventListener("click", () => {
      const selected = question.querySelector("input[type=radio]:checked");
      if (!selected) return;

      const isCorrect = selected.value === correctAnswer;
      feedback.hidden = false;
      feedback.classList.toggle("correct", isCorrect);
      feedback.classList.toggle("incorrect", !isCorrect);

      feedback.querySelectorAll("[data-on]").forEach((el) => {
        const show = (isCorrect && el.dataset.on === "correct") ||
                     (!isCorrect && el.dataset.on === "incorrect");
        el.style.display = show ? "" : "none";
      });
    });
  });
});
