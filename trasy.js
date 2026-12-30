(function () {
  var preview = document.getElementById("trasy-app");
  var manage = document.getElementById("trasy-manage");
  var mount = manage || preview;
  if (!mount || !window.Vue) return;

  var images = [
    { value: "img/08-cbr-bok.jpg", label: "Tor, CBR z boku" },
    { value: "img/07-tor-zakret.jpg", label: "Tor, zakręt" },
    { value: "img/13-luk.jpg", label: "Tor, łuk" },
    { value: "img/09-dwoch-na-torze.jpg", label: "Tor, dwa motocykle" },
    { value: "img/11-warsztat.jpg", label: "Garaż, warsztat" },
    { value: "img/14-garaz-rama.jpg", label: "Garaż, rama" },
    { value: "img/10-tor-opony.jpg", label: "Tor, opony" },
    { value: "img/12-garaz-cbr.jpg", label: "Garaż, CBR" },
    { value: "img/01-cbr-port.png", label: "Droga, nabrzeże" },
    { value: "img/02-sunset-helmet.png", label: "Droga, kask" },
    { value: "img/03-two-riders.png", label: "Droga, dwóch kierowców" },
    { value: "img/04-gas-station.png", label: "Droga, stacja" },
    { value: "img/05-two-bikes.png", label: "Droga, dwie Hondy" },
    { value: "img/06-mirror-river.png", label: "Droga, lusterko" },
  ];

  function emptyForm() {
    return { cat: "tor", km: "", image: images[0].value };
  }

  Vue.createApp({
    data: function () {
      return {
        manage: Boolean(manage),
        categories: [
          { id: "wszystkie", label: "Wszystkie" },
          { id: "tor", label: "Tor" },
          { id: "ekipa", label: "Ekipa" },
          { id: "garaz", label: "Garaż" },
        ],
        images: images,
        active: "wszystkie",
        selected: null,
        rides: [],
        loading: true,
        loadError: "",
        stats: null,
        sort: "id",
        formOk: false,
        form: emptyForm(),
        adminToken: sessionStorage.getItem("ostrymoto-admin") || "",
        editingId: null,
        formErrors: {},
        formMessage: "",
        saving: false,
      };
    },
    computed: {
      filtered: function () {
        if (this.active === "wszystkie") return this.rides;
        var active = this.active;
        return this.rides.filter(function (ride) {
          return ride.cat === active;
        });
      },
      totalKm: function () {
        return this.filtered.reduce(function (sum, ride) {
          return sum + ride.km;
        }, 0);
      },
    },
    watch: {
      sort: function () {
        this.loadRides();
      },
    },
    mounted: function () {
      this.loadRides();
      if (this.manage) this.loadStats();
    },
    methods: {
      loadRides: function () {
        var self = this;
        self.loading = true;
        self.loadError = "";
        var query = self.sort && self.sort !== "id" ? "?sort=" + encodeURIComponent(self.sort) : "";
        fetch("/api/rides" + query)
          .then(function (response) {
            if (!response.ok) throw new Error("Nie udało się pobrać tras.");
            return response.json();
          })
          .then(function (rides) {
            self.rides = rides;
          })
          .catch(function () {
            self.loadError = "Nie udało się pobrać tras z serwera.";
          })
          .finally(function () {
            self.loading = false;
          });
      },
      loadStats: function () {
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
            self.stats = null;
          });
      },
      open: function (ride) {
        this.selected = ride;
        var el = document.getElementById("rideModal");
        if (!el || !window.bootstrap) return;
        this.$nextTick(function () {
          bootstrap.Modal.getOrCreateInstance(el).show();
        });
      },
      startEdit: function (ride) {
        this.editingId = ride.id;
        this.form = { cat: ride.cat, km: ride.km, image: ride.image };
        this.formErrors = {};
        this.formMessage = "";
        this.formOk = false;
        var form = document.getElementById("ride-form");
        if (form) form.scrollIntoView({ behavior: "smooth", block: "start" });
      },
      cancelEdit: function () {
        this.editingId = null;
        this.form = emptyForm();
        this.formErrors = {};
        this.formMessage = "";
      },
      clientErrors: function () {
        var errors = {};
        var km = Number(this.form.km);
        if (!this.adminToken) errors.token = "Podaj kod edycji z pliku .env.";
        if (!this.form.cat) errors.cat = "Wybierz kategorię.";
        if (!Number.isInteger(km) || km < 1 || km > 2000) {
          errors.km = "Kilometry muszą być liczbą od 1 do 2000.";
        }
        if (!this.form.image) errors.image = "Wybierz zdjęcie.";
        return errors;
      },
      saveRide: function () {
        var self = this;
        self.formErrors = self.clientErrors();
        self.formMessage = "";
        self.formOk = false;
        if (Object.keys(self.formErrors).length) return;

        var payload = {
          cat: self.form.cat,
          km: Number(self.form.km),
          image: self.form.image,
        };
        var url = self.editingId ? "/api/rides/" + self.editingId : "/api/rides";
        var method = self.editingId ? "PUT" : "POST";
        self.saving = true;

        sessionStorage.setItem("ostrymoto-admin", self.adminToken);
        fetch(url, {
          method: method,
          headers: {
            "Content-Type": "application/json",
            "X-Admin-Token": self.adminToken,
          },
          body: JSON.stringify(payload),
        })
          .then(function (response) {
            return response.json().then(function (body) {
              return { ok: response.ok, body: body };
            });
          })
          .then(function (result) {
            if (!result.ok) {
              self.formErrors = result.body.errors || {};
              self.formMessage = result.body.error || "Serwer odrzucił formularz.";
              self.formOk = false;
              return;
            }
            var saved = self.editingId ? "Wyjazd zapisany." : "Wyjazd dodany.";
            self.cancelEdit();
            self.formMessage = saved;
            self.formOk = true;
            self.loadRides();
            self.loadStats();
          })
          .catch(function () {
            self.formMessage = "Brak połączenia z serwerem.";
          })
          .finally(function () {
            self.saving = false;
          });
      },
      removeRide: function (ride) {
        var self = this;
        if (!window.confirm("Usunąć ten wyjazd z dziennika?")) return;
        if (!self.adminToken) {
          self.formErrors = { token: "Podaj kod edycji z pliku .env." };
          return;
        }
        fetch("/api/rides/" + ride.id, {
          method: "DELETE",
          headers: { "X-Admin-Token": self.adminToken },
        })
          .then(function (response) {
            if (response.status === 401) {
              self.formMessage = "Kod edycji jest niepoprawny.";
              self.formOk = false;
              return;
            }
            if (!response.ok && response.status !== 204) {
              throw new Error("delete failed");
            }
            if (self.editingId === ride.id) self.cancelEdit();
            self.formMessage = "Wyjazd usunięty.";
            self.formOk = true;
            self.loadRides();
            self.loadStats();
          })
          .catch(function () {
            self.loadError = "Nie udało się usunąć wyjazdu.";
          });
      },
    },
  }).mount(mount);
})();
