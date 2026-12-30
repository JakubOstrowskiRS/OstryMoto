(function () {
  var mount = document.getElementById("api-docs");
  if (!mount || !window.Vue) return;

  Vue.createApp({
    data: function () {
      return {
        stats: null,
        error: "",
      };
    },
    mounted: function () {
      var self = this;
      fetch("/api/stats")
        .then(function (response) {
          if (!response.ok) throw new Error("stats");
          return response.json();
        })
        .then(function (stats) {
          self.stats = stats;
        })
        .catch(function () {
          self.error = "Nie udało się pobrać statystyk z API.";
        });
    },
  }).mount(mount);
})();
