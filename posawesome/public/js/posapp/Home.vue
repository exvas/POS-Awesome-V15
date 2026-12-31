<template>
  <v-app class="container1">
    <v-main>
      <Navbar @changePage="setPage($event)"></Navbar>
      <component v-bind:is="page" class="mx-4 md-4"></component>
    </v-main>
  </v-app>
</template>

<script>
import Navbar from './components/Navbar.vue';
import POS from './components/pos/Pos.vue';
import Payments from './components/payments/Pay.vue';

export default {
  data: function () {
    return {
      page: 'POS',
    };
  },
  components: {
    Navbar,
    POS,
    Payments,
  },
  methods: {
    setPage(page) {
      this.page = page;
    },
    remove_frappe_nav() {
      this.$nextTick(function () {
        $('.page-head').remove();
        $('.navbar.navbar-default.navbar-fixed-top').remove();
        // Frappe v16 sidebar and icon rail: hidden on the POS page only, back on every other page
        if (!document.getElementById('posa-full-screen')) {
          $('head').append(
            '<style id="posa-full-screen">body[data-route="posapp"] .dock, body[data-route="posapp"] .body-sidebar-container { display: none !important; }</style>'
          );
        }
        $('.sticky-top').hide();
      });
    },
  },
  mounted() {
    this.remove_frappe_nav();
  },
  updated() { },
  created: function () {
    setTimeout(() => {
      this.remove_frappe_nav();
    }, 1000);
  },
};
</script>

<style scoped>
.container1 {
  margin-top: 0px;
}
</style>
