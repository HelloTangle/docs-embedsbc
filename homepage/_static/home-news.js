const newsGrid = document.getElementById("dynamic-news-container");
const newsStatus = document.getElementById("home-news-status");
const newsTemplate = document.getElementById("home-news-card");
const postEndpoint = "https://www.embedsbc.com/wp-json/wp/v2/posts?_embed&per_page=9";
const dateFormatter = new Intl.DateTimeFormat("en-US", {
  year: "numeric",
  month: "short",
  day: "numeric",
});

function plainText(html = "") {
  return new DOMParser().parseFromString(html, "text/html").body.textContent.trim();
}

function createNewsCard(post) {
  const card = newsTemplate.content.cloneNode(true);
  const link = card.querySelector(".news-link");
  link.href = post.link;
  link.textContent = plainText(post.title.rendered);

  const date = new Date(post.date);
  const time = card.querySelector("time");
  time.dateTime = date.toISOString();
  time.textContent = dateFormatter.format(date);
  card.querySelector(".news-excerpt").textContent = plainText(post.excerpt?.rendered);

  const media = post._embedded?.["wp:featuredmedia"]?.[0];
  const sizes = media?.media_details?.sizes;
  const thumbnail = sizes?.medium_large?.source_url || sizes?.medium?.source_url || media?.source_url;
  const image = card.querySelector("img");
  const removeMedia = () => (image.closest(".news-media") || image).remove();
  if (thumbnail) {
    image.addEventListener("error", removeMedia, { once: true });
    image.src = thumbnail;
  } else {
    removeMedia();
  }
  return card;
}

fetch(postEndpoint)
  .then(response => {
    if (!response.ok) throw new Error("The news feed is unavailable.");
    return response.json();
  })
  .then(posts => {
    if (posts.length === 0) {
      newsStatus.textContent = "No recent articles are available.";
      return;
    }
    newsGrid.append(...posts.map(createNewsCard));
    newsStatus.hidden = true;
  })
  .catch(() => {
    newsStatus.textContent = "Latest articles are temporarily unavailable. Visit EmbedSBC for updates.";
  });
