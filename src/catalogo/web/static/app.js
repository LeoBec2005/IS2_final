const notice = document.querySelector("#notice");
const endpoints = {
  products: "/products",
  categories: "/categories",
  customers: "/customers",
  orders: "/orders",
};

async function request(path, options = {}) {
  const response = await fetch(path, {
    ...options,
    headers: { "Content-Type": "application/json", ...options.headers },
  });
  const data = response.status === 204 ? null : await response.json();
  if (!response.ok) throw new Error(data?.error || `Error HTTP ${response.status}`);
  return data;
}

function showNotice(message, isError = false) {
  notice.textContent = message;
  notice.classList.toggle("error", isError);
}

function record(text, detail = "") {
  const li = document.createElement("li");
  const title = document.createElement("span");
  const value = document.createElement("span");
  title.textContent = text;
  value.textContent = detail;
  li.append(title, value);
  return li;
}

async function refresh() {
  const [products, categories, customers, orders] = await Promise.all([
    request(endpoints.products),
    request(endpoints.categories),
    request(endpoints.customers),
    request(endpoints.orders),
  ]);
  const productList = document.querySelector("#products");
  productList.replaceChildren(...products.map((item) => record(item.name, `$${item.price}`)));
  const categoryList = document.querySelector("#categories");
  categoryList.replaceChildren(...categories.map((item) => record(item.name, item.description)));
  const customerList = document.querySelector("#customers");
  customerList.replaceChildren(...customers.map((item) => record(item.name, item.email)));
  const orderList = document.querySelector("#orders");
  orderList.replaceChildren(...orders.slice(-5).reverse().map(
    (item) => record(`Pedido #${item.id} · Cliente ${item.customer_id}`, `$${item.total}`),
  ));
  fillSelect("#order-customer", customers, (item) => `${item.name} (${item.email})`);
  fillSelect("#order-product", products, (item) => `${item.name} ($${item.price})`);
}

function fillSelect(selector, items, label) {
  const select = document.querySelector(selector);
  const placeholder = document.createElement("option");
  placeholder.value = "";
  placeholder.textContent = items.length ? "Seleccionar..." : "Sin registros disponibles";
  select.replaceChildren(placeholder);
  for (const item of items) {
    const option = document.createElement("option");
    option.value = item.id;
    option.textContent = label(item);
    select.append(option);
  }
}

function formValues(form) {
  return Object.fromEntries(new FormData(form).entries());
}

function handleForm(id, endpoint, transform = (values) => values) {
  document.querySelector(id).addEventListener("submit", async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    try {
      await request(endpoint, {
        method: "POST",
        body: JSON.stringify(transform(formValues(form))),
      });
      form.reset();
      await refresh();
      showNotice("Cambios guardados correctamente.");
    } catch (error) {
      showNotice(error.message, true);
    }
  });
}

handleForm("#product-form", endpoints.products, (values) => ({
  ...values,
  price: Number(values.price).toFixed(2),
}));
handleForm("#category-form", endpoints.categories);
handleForm("#customer-form", endpoints.customers);
handleForm("#order-form", endpoints.orders, (values) => ({
  customer_id: Number(values.customer_id),
  items: [{ product_id: Number(values.product_id), quantity: Number(values.quantity) }],
}));

refresh().catch((error) => showNotice(error.message, true));
