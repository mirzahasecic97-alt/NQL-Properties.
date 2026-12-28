/* The contact form. One choice first; it files the lead (purpose, subject,
   seller or rental marker) and opens the fields that fit. Same values as
   before, so the CRM reads every enquiry the way it always has. */
(function () {
  var form = document.getElementById("contact"); if (!form) return;
  var el = form.elements, grid = form.querySelector(".choose"), rest = form.querySelector("[data-fields]"), btns = [].slice.call(grid.children), wa = form.querySelector("[data-wa]");
  var ASK = { Purchase: "Where are you looking, and what would the house need to have?", Invest: "What kind of project interests you, and roughly how much would you place?", Rent: "Where, when, for how many, and is it a house, a yacht or both?", Sell: "Where is the property, and when are you thinking of selling?", Experience: "Tell us what you have in mind. A dinner, a journey, a day, anything." };
  var HI = { Rent: "I am looking for a villa", Purchase: "I am looking for a house to buy", Invest: "I am interested in an investment", Sell: "I have a property to sell", Experience: "I would like you to arrange something" };
  var q = new URLSearchParams(location.search), place = q.get("place") || "";
  function choose(k) {
    btns.forEach(function (b) { b.setAttribute("aria-pressed", b.dataset.choice === k); });
    el.purpose.value = k; el._subject.value = k + " enquiry - NQL Group";
    el.enquiry_type.disabled = k !== "Sell" && k !== "Rent";
    el.enquiry_type.value = k === "Sell" ? "Seller enquiry" : k === "Rent" ? "Rental enquiry" : "";
    form.querySelector("[data-extras]").hidden = k === "Sell";
    form.querySelector("[data-budget]").hidden = k === "Sell" || k === "Experience";
    form.querySelector("[data-budget] span").textContent = k === "Rent" ? "Budget per night" : "Budget, roughly";
    form.querySelector("[data-ask]").textContent = ASK[k];
    rest.hidden = false; line(k);
  }
  function line(k) { wa.href = "https://wa.me/3548572319?text=" + encodeURIComponent("Hello NQL, " + (HI[k] || "I have a question") + (place && k === "Rent" ? " in " + place : "") + "."); }
  line("");
  btns.forEach(function (b) { b.addEventListener("click", function () { choose(b.dataset.choice); rest.scrollIntoView({ block: "start" }); }); });
  var raw = q.get("about") || "", about = raw.toLowerCase(), topic = "";
  if (raw.indexOf(" - ") > 0) { topic = raw.split(" - ").slice(1).join(" - "); about = about.split(" - ")[0]; }
  var MAP = { rentals: "Rent", rent: "Rent", yachts: "Rent", lifestyle: "Experience", experience: "Experience", experiences: "Experience", invest: "Invest", investment: "Invest", purchase: "Purchase", buy: "Purchase", sell: "Sell", selling: "Sell" };
  el.location_detail.value = place;
  if (MAP[about]) {
    choose(MAP[about]);
    if (!el.message.value) el.message.value = topic ? "I am interested in " + topic + ". " : q.get("villa") ? "I would like to rent " + q.get("villa") + ". Dates: " : place ? "I am looking for " + (about === "yachts" ? "a yacht" : "a villa") + " in " + place + ". Dates: " : about === "yachts" ? "I am interested in yachts. " : "";
  }
})();
