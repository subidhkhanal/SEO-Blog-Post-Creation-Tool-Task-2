import streamlit as st
from scraper import scrape_flipkart_products
from keyword_research import get_autocomplete_suggestions, cluster_keywords
from blog_generator import generate_blog
from publisher import publish_to_devto
from utils import log_run


st.set_page_config(page_title="SEO Blog Creator", page_icon="📝", layout="centered")
st.title("SEO Blog Post Creator")
st.caption("Scrape trending products → Research keywords → Generate & publish SEO blogs")

# ── Session state initialization ──
for key in ["products", "selected_index", "keywords", "suggestions", "blog", "search_query", "using_fallback"]:
    if key not in st.session_state:
        st.session_state[key] = None

# ═══════════════════════════════════════════
# Section 1: Product Discovery
# ═══════════════════════════════════════════
st.header("1. Product Discovery")

search_query = st.text_input("Search for products", placeholder="e.g. wireless earbuds, best kitchen gadgets")

if st.button("Search Products"):
    if not search_query.strip():
        st.error("Please enter a search query.")
    else:
        with st.spinner("Searching Flipkart products..."):
            products = scrape_flipkart_products(search_query.strip())

        if not products:
            st.error("No products found and no fallback data available.")
        else:
            st.session_state.products = products
            st.session_state.search_query = search_query.strip()
            st.session_state.selected_index = None
            st.session_state.keywords = None
            st.session_state.suggestions = None
            st.session_state.blog = None

            # Check if fallback was used (no image URLs typically means fallback)
            from scraper import _load_fallback_data
            fallback = _load_fallback_data()
            if products == fallback:
                st.session_state.using_fallback = True
            else:
                st.session_state.using_fallback = False

# Display products if available
if st.session_state.products:
    if st.session_state.using_fallback:
        st.warning("Live scraping unavailable. Using cached sample data.")

    products = st.session_state.products
    product_names = [f"{p['name']} — {p.get('price', 'N/A')}" for p in products]

    selected = st.radio("Select a product:", product_names, index=None)

    if selected:
        st.session_state.selected_index = product_names.index(selected)

    # Show product details in a table
    with st.expander("View all products", expanded=False):
        table_data = []
        for p in products:
            table_data.append({
                "Name": p["name"],
                "Price": p.get("price", "N/A"),
                "Rating": p.get("rating", "N/A"),
                "Store": p.get("store", "N/A"),
            })
        st.table(table_data)

# ═══════════════════════════════════════════
# Section 2: Generate & Publish
# ═══════════════════════════════════════════
if st.session_state.selected_index is not None:
    st.header("2. Generate & Publish")

    product = st.session_state.products[st.session_state.selected_index]
    st.info(f"Selected: **{product['name']}** — {product.get('price', 'N/A')}")

    # ── Keyword Research + Blog Generation ──
    def run_pipeline():
        """Run keyword research and blog generation."""
        with st.spinner("Fetching autocomplete suggestions..."):
            suggestions = get_autocomplete_suggestions(product["name"])
            st.session_state.suggestions = suggestions

        with st.spinner("Clustering keywords with AI..."):
            keywords = cluster_keywords(product["name"], suggestions)
            st.session_state.keywords = keywords

        with st.spinner("Generating SEO blog post..."):
            blog = generate_blog(product, keywords)
            st.session_state.blog = blog

    # Auto-run pipeline if no blog yet for this product
    if st.session_state.blog is None:
        try:
            run_pipeline()
        except Exception as e:
            st.error(f"Pipeline error: {str(e)}")

    # ── Display Keywords ──
    if st.session_state.keywords:
        with st.expander("SEO Keywords", expanded=False):
            kw = st.session_state.keywords

            if st.session_state.suggestions:
                st.write("**Autocomplete Suggestions:**")
                st.write(", ".join(st.session_state.suggestions))
                st.divider()

            st.write(f"**Primary:** {kw['primary']['keyword']} ({kw['primary']['type']})")
            for s in kw["secondary"]:
                st.write(f"**Secondary:** {s['keyword']} ({s['type']})")
            st.write(f"**Long-tail:** {kw['long_tail']['keyword']} ({kw['long_tail']['type']})")

    # ── Display Blog Preview ──
    if st.session_state.blog:
        blog = st.session_state.blog
        st.subheader(blog["title"])
        st.caption(f"Meta: {blog['meta_description']}")

        st.markdown("---")
        st.markdown(blog["body_html"], unsafe_allow_html=True)
        st.markdown("---")

        st.write("**Tags:** " + ", ".join(blog.get("tags", [])))

        # ── Action Buttons ──
        col1, col2 = st.columns(2)

        with col1:
            if st.button("Regenerate Blog"):
                st.session_state.blog = None
                try:
                    with st.spinner("Regenerating blog post..."):
                        new_blog = generate_blog(product, st.session_state.keywords)
                        st.session_state.blog = new_blog
                    st.rerun()
                except Exception as e:
                    st.error(f"Regeneration failed: {str(e)}")

        with col2:
            if st.button("Publish to Dev.to"):
                with st.spinner("Publishing to Dev.to..."):
                    result = publish_to_devto(blog)

                if result["success"]:
                    st.success("Published successfully!")
                    st.markdown(f"[View on Dev.to]({result['url']})")
                    log_run(
                        search_query=st.session_state.search_query,
                        product_name=product["name"],
                        primary_keyword=st.session_state.keywords["primary"]["keyword"],
                        blog_title=blog["title"],
                        devto_url=result["url"],
                        status="published",
                    )
                else:
                    st.warning(f"Dev.to publishing failed: {result['error']}")
                    if result["local_path"]:
                        st.info(f"Blog saved locally: `{result['local_path']}`")
                    log_run(
                        search_query=st.session_state.search_query,
                        product_name=product["name"],
                        primary_keyword=st.session_state.keywords["primary"]["keyword"],
                        blog_title=blog["title"],
                        devto_url=None,
                        status="fallback_local",
                    )
