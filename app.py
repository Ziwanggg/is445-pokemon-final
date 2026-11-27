from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st



#Setup
st.set_page_config(page_title="Black Bolt and White Flare", layout="centered")

folder = Path(__file__).parent
black_bolt = pd.read_csv(folder / "SVBlackBoltProductsAndPrices.csv")
white_flare = pd.read_csv(folder / "SVWhiteFlareProductsAndPrices.csv")

required = ["extNumber", "extRarity", "marketPrice"]
black_cards = black_bolt.dropna(subset=required).copy()
white_cards = white_flare.dropna(subset=required).copy()

black_cards["set_name"] = "Black Bolt"
white_cards["set_name"] = "White Flare"
cards = pd.concat([black_cards, white_cards], ignore_index=True)

prices_by_set = cards.groupby("set_name")["marketPrice"]
benchmarks = pd.DataFrame({
    "Median price": prices_by_set.median(),
    "Top 10% cutoff": prices_by_set.quantile(0.90),
})

black_median = benchmarks.loc["Black Bolt", "Median price"]
white_median = benchmarks.loc["White Flare", "Median price"]
black_cutoff = benchmarks.loc["Black Bolt", "Top 10% cutoff"]
white_cutoff = benchmarks.loc["White Flare", "Top 10% cutoff"]



#Title
st.title("Black Bolt and White Flare: Do Rarer Pokémon Cards Cost More?")
st.caption("By Zi Wang")
st.markdown(
    "One Zekrom ex card had a market price of **56 cents**. Another version "
    "of Zekrom ex, released in the same set, was priced at **\\$554.78**. "
    "Both feature the same black dragon. What changes from one card to the next?"
)


#Intro
poster_url = (
    "https://www.pokemoncenter.com/images/DAMRoot/High/10015/"
    "P10708_10-10040-108_04.jpg"
)
poster_source = (
    "https://www.pokemoncenter.com/en-ca/product/10-10040-108/"
    "pokemon-tcg-unova-poster-collection"
)

st.image(poster_url, use_container_width=True)

st.write(
    "A Pokémon card can have two lives: one on the game table and another "
    "in a collector’s binder. In the Pokémon Trading Card Game (TCG), two "
    "players face off with 60-card decks. They take turns attaching Energy "
    "to their Pokémon and using attacks. Knocking out an opposing Pokémon "
    "earns Prize cards, and taking all six is one way to win. A collector "
    "might look at the same card and notice something else first: the artwork, "
    "the foil pattern, or the rarity symbol near the bottom."
)

st.write(
    "Zekrom and Reshiram came to the card game from Unova, the region featured "
    "in the Pokémon Black and Pokémon White video games. The two dragons appeared "
    "on opposite-colored covers: Reshiram, the white dragon associated with truth, "
    "appeared on Pokémon Black. Zekrom, the black dragon associated with ideals, "
    "appeared on Pokémon White. Both later appeared in the Black & White card set, "
    "with artwork that stretched across the entire card."
)

st.write(
    "In 2025, the card game returned to Unova with two sets released together. "
    "Black Bolt put Zekrom in the spotlight, and White Flare did the same for "
    "Reshiram. Each set includes four versions of its featured dragon, from "
    "Double Rare to Black White Rare. Their prices raise two questions: "
    "How closely does price follow rarity? And what counts as expensive "
    "in a set where a typical card costs about 40 cents?"
)

st.caption(
    "Background: [Pokémon TCG rules]"
    "(https://www.pokemon.com/static-assets/content-assets/cms2/pdf/trading-card-game/rulebook/par_rulebook_en.pdf)"
    " · [Pokémon Black and White video games]"
    "(https://www.pokemon.com/uk/pokemon-video-games/pokemon-black-version-and-pokemon-white-version/)"
    " · [Original Black & White card set]"
    "(https://www.pokemon.com/us/pokemon-tcg/black-white)"
    " · [Black Bolt and White Flare expansions]"
    "(https://www.pokemon.com/us/pokemon-tcg/product-gallery/scarlet-violet-black-bolt-and-white-flare-booster-bundles)"
)



#Part 1
st.header("What counts as expensive?")

st.write(
    f"The price data cover {len(black_cards)} card versions from Black Bolt "
    f"and {len(white_cards)} from White Flare. Each version counts separately. "
    "A card with a regular finish and one with a shiny pattern can share "
    "a name and card number but have different market prices."
)

plot_data = benchmarks.reset_index().melt(
    id_vars="set_name",
    var_name="measure",
    value_name="price",
)

base = alt.Chart(plot_data).encode(
    x=alt.X(
        "price:Q",
        title="Market price (USD)",
        scale=alt.Scale(domain=[0, plot_data["price"].max() * 1.3]),
        axis=alt.Axis(format="$,.0f", tickCount=6),
    ),
    y=alt.Y(
        "set_name:N",
        title=None,
        sort=["Black Bolt", "White Flare"],
        scale=alt.Scale(type="point", padding=0.5),
        axis=alt.Axis(labelFontSize=14, labelPadding=10),
    ),
)

dots = base.mark_circle(size=170, opacity=1).encode(
    color=alt.Color(
        "measure:N",
        title=None,
        scale=alt.Scale(
            domain=["Median price", "Top 10% cutoff"],
            range=["#55D6E8", "#FFBF69"],
        ),
        legend=alt.Legend(orient="top"),
    ),
    tooltip=[
        alt.Tooltip("set_name:N", title="Set"),
        alt.Tooltip("measure:N", title="Measure"),
        alt.Tooltip("price:Q", title="Market price", format="$.2f"),
    ],
)

label_style = {
    "align": "left",
    "baseline": "middle",
    "dx": 11,
    "fontSize": 15,
    "fontWeight": "bold",
}
price_text = alt.Text("price:Q", format="$.2f")

outline = base.mark_text(
    **label_style, stroke="#17212B", strokeWidth=3
).encode(text=price_text)

labels = base.mark_text(
    **label_style, color="white"
).encode(text=price_text)

chart = (dots + outline + labels).properties(height=280)
st.altair_chart(chart, use_container_width=True)

st.caption("Visualization by Zi Wang · [View chart code](https://github.com/Ziwanggg/is445-pokemon-final/blob/main/app.py#L101-L167)")

st.markdown(
    f"The median prices were just two cents apart: **\\${black_median:.2f}** "
    f"for Black Bolt and **\\${white_median:.2f}** for White Flare. "
    "The gap widened at the expensive end. The cutoff for the top 10% was "
    f"**\\${black_cutoff:.2f}** in Black Bolt and **\\${white_cutoff:.2f}** "
    "in White Flare. Which versions of Zekrom and Reshiram crossed those marks?"
)

st.caption(
    "Market price data from TCGplayer via TCGCSV. "
    "[Black Bolt CSV](https://tcgcsv.com/tcgplayer/3/24325/ProductsAndPrices.csv)"
    " · "
    "[White Flare CSV](https://tcgcsv.com/tcgplayer/3/24326/ProductsAndPrices.csv)"
)



#Part 2
st.header("Same Pokémon, different prices")

st.write(
    "The name on a Pokémon card tells only part of the story. "
    "Black Bolt has four versions of Zekrom ex, and White Flare has four "
    "versions of Reshiram ex. Both charts use the same price scale. "
    "Below each chart, the cards appear from lowest to highest market price."
)

dragons = cards.loc[
    cards["name"].str.match(r"^(Zekrom|Reshiram)\b", case=False, na=False)
].copy()

dragons["pokemon"] = dragons["name"].str.extract(r"^(\w+)", expand=False).str.title()
dragons["display_name"] = (
    dragons["name"]
    .str.replace(r"\s*[-–—]\s*\d+/\d+\s*$", "", regex=True)
    .str.strip()
)
dragons["row_label"] = dragons["display_name"] + " · " + dragons["extRarity"]

max_price = dragons["marketPrice"].max()

for pokemon in ["Zekrom", "Reshiram"]:
    versions = (
        dragons.loc[dragons["pokemon"] == pokemon]
        .sort_values(["marketPrice", "extNumber"])
        .reset_index(drop=True)
    )

    if versions.empty:
        continue

    set_name = versions.loc[0, "set_name"]
    st.subheader(f"{pokemon} in {set_name}")

    base_versions = alt.Chart(versions).encode(
        x=alt.X(
            "marketPrice:Q",
            title="Market price (USD)",
            scale=alt.Scale(domain=[0, max_price * 1.2]),
            axis=alt.Axis(format="$,.0f", tickCount=6),
        ),
        y=alt.Y(
            "row_label:N",
            title=None,
            sort=versions["row_label"].tolist(),
            axis=alt.Axis(labelLimit=320, labelFontSize=13, labelPadding=10),
        ),
    )

    points = base_versions.mark_circle(
        size=140, color="#55D6E8", opacity=1
    ).encode(
        tooltip=[
            alt.Tooltip("display_name:N", title="Card"),
            alt.Tooltip("extRarity:N", title="Rarity"),
            alt.Tooltip("extNumber:N", title="Card number"),
            alt.Tooltip("subTypeName:N", title="Finish"),
            alt.Tooltip("marketPrice:Q", title="Market price", format="$.2f"),
        ]
    )

    price_text = alt.Text("marketPrice:Q", format="$.2f")

    price_outline = base_versions.mark_text(
        **label_style, stroke="#17212B", strokeWidth=3
    ).encode(text=price_text)

    price_labels = base_versions.mark_text(
        **label_style, color="white"
    ).encode(text=price_text)

    version_chart = (points + price_outline + price_labels).properties(
        height=alt.Step(44)
    )
    st.altair_chart(version_chart, use_container_width=True)
    
    st.caption("Visualization by Zi Wang · [View chart code](https://github.com/Ziwanggg/is445-pokemon-final/blob/main/app.py#L#L189-L265)")

    columns = st.columns(len(versions))
    for column, card in zip(columns, versions.itertuples(index=False)):
        with column:
            if pd.notna(card.imageUrl) and card.imageUrl.strip():
                st.image(card.imageUrl, use_container_width=True)

            st.markdown(f"**{card.extRarity}**")
            st.markdown(f"\\${card.marketPrice:,.2f}")

            if pd.notna(card.url):
                st.caption(f"[Card #{card.extNumber} · TCGplayer]({card.url})")

    lowest = versions.iloc[0]
    highest = versions.iloc[-1]

    if lowest["marketPrice"] > 0:
        ratio = highest["marketPrice"] / lowest["marketPrice"]
        st.markdown(
            f"The **{lowest['extRarity']} {lowest['display_name']}** "
            f"(#{lowest['extNumber']}) had a market price of "
            f"**\\${lowest['marketPrice']:,.2f}**. "
            f"The **{highest['extRarity']}** version (#{highest['extNumber']}) "
            f"reached **\\${highest['marketPrice']:,.2f}**, "
            f"about **{ratio:,.0f} times as much**."
        )

st.write(
    "In both sets, the Black White Rare version had the highest market price "
    "among the four versions shown. How did each dragon compare with other "
    "cards of the same rarity in its set?"
)



#Part 3.1
st.header("When does a less rare card cost more?")

st.write(
    "For both Zekrom and Reshiram, the four versions climbed in price as "
    "their rarity increased. Does the same pattern hold for other cards? "
    "Two labels offer a way to test it: Uncommon and Illustration Rare. "
    "Pick an Uncommon card below to see how many Illustration Rare versions "
    "in the same set had a lower market price."
)

selected_set = st.radio(
    "Choose a set",
    ["Black Bolt", "White Flare"],
    horizontal=True,
    key="rarity_reversal_set",
)

set_cards = cards.loc[cards["set_name"].eq(selected_set)].copy()
set_cards["finish"] = set_cards["subTypeName"].fillna("Unspecified finish")

uncommon = (
    set_cards.loc[set_cards["extRarity"].eq("Uncommon")]
    .sort_values(["marketPrice", "name", "finish"], ascending=[False, True, True])
    .reset_index(drop=True)
)

illustration = (
    set_cards.loc[set_cards["extRarity"].eq("Illustration Rare")]
    .sort_values(["marketPrice", "name", "finish"])
    .reset_index(drop=True)
)

if uncommon.empty or illustration.empty:
    st.info(f"{selected_set} needs records in both rarity groups for this comparison.")
else:
    uncommon["version_id"] = uncommon.index.astype(str)
    uncommon["price_order"] = uncommon.index + 1
    illustration["price_order"] = illustration.index + 1

    st.subheader("Pick an Uncommon card")

    st.write(
        f"Each dot is one of the {len(uncommon)} Uncommon versions in "
        f"{selected_set}. The most expensive version is selected to start. "
        "Click another dot to change the comparison. Hover over a dot to "
        "see its name, finish, and price."
    )

    pick_card = alt.selection_point(
        name="pick_uncommon",
        fields=["version_id"],
        on="click",
        toggle=False,
        clear=False,
        value=[{"version_id": "0"}],
    )

    uncommon_chart = (
        alt.Chart(uncommon)
        .mark_circle(size=85, cursor="pointer")
        .encode(
            x=alt.X(
                "marketPrice:Q",
                title="Uncommon market price (USD)",
                scale=alt.Scale(zero=True),
                axis=alt.Axis(format="$~g", tickCount=6),
            ),
            y=alt.Y(
                "price_order:Q",
                title="Price rank",
                scale=alt.Scale(reverse=True, zero=False),
                axis=alt.Axis(tickMinStep=1, tickCount=5),
            ),
            color=alt.condition(
                pick_card, alt.value("#FFBF69"), alt.value("#55B9C9")
            ),
            opacity=alt.condition(pick_card, alt.value(1), alt.value(0.7)),
            tooltip=[
                alt.Tooltip("name:N", title="Card"),
                alt.Tooltip("extNumber:N", title="Card number"),
                alt.Tooltip("finish:N", title="Finish"),
                alt.Tooltip("marketPrice:Q", title="Market price", format="$.2f"),
            ],
        )
        .add_params(pick_card)
        .properties(height=250)
    )

    event = st.altair_chart(
        uncommon_chart,
        use_container_width=True,
        key=f"uncommon_chart_{selected_set}",
        on_select="rerun",
        selection_mode="pick_uncommon",
    )

    selection = event.selection.get("pick_uncommon", [])
    selected_id = str(selection[0]["version_id"]) if selection else "0"
    chosen = uncommon.loc[uncommon["version_id"].eq(selected_id)].iloc[0]
    chosen_price = float(chosen["marketPrice"])

    illustration["costs_less"] = illustration["marketPrice"].lt(chosen_price)
    cheaper_count = int(illustration["costs_less"].sum())
    rare_total = len(illustration)

    st.subheader("How many Illustration Rares cost less?")

    image_column, text_column = st.columns([1, 3])

    with image_column:
        if pd.notna(chosen["imageUrl"]) and str(chosen["imageUrl"]).strip():
            st.image(chosen["imageUrl"], use_container_width=True)
        if pd.notna(chosen["url"]):
            st.caption(f"[Card image: TCGplayer]({chosen['url']})")

    with text_column:
        st.markdown(f"**{chosen['name']}**")
        st.write(f"Uncommon · {chosen['finish']} · #{chosen['extNumber']}")
        st.metric("Market price", f"${chosen_price:,.2f}")
        st.markdown(
            f"This version cost more than **{cheaper_count} of "
            f"{rare_total}** Illustration Rare versions in {selected_set}."
        )

    st.write(
        "The gold line marks the selected Uncommon card’s price. "
        "Each dot is an Illustration Rare version. Blue dots to the left "
        "of the line cost less. Hover over one to identify the card."
    )

    price_limit = max(chosen_price, illustration["marketPrice"].max()) * 1.08
    comparison_scale = alt.Scale(domain=[0, price_limit])

    rare_points = (
        alt.Chart(illustration)
        .mark_circle(size=95, opacity=0.9)
        .encode(
            x=alt.X(
                "marketPrice:Q",
                title="Market price (USD)",
                scale=comparison_scale,
                axis=alt.Axis(format="$~g", tickCount=6),
            ),
            y=alt.Y(
                "price_order:Q",
                title="Versions, cheapest first",
                scale=alt.Scale(reverse=True, zero=False),
                axis=alt.Axis(labels=False, ticks=False, domain=False),
            ),
            color=alt.condition(
                alt.datum.costs_less,
                alt.value("#55D6E8"),
                alt.value("#8795A5"),
            ),
            tooltip=[
                alt.Tooltip("name:N", title="Illustration Rare"),
                alt.Tooltip("extNumber:N", title="Card number"),
                alt.Tooltip("finish:N", title="Finish"),
                alt.Tooltip("marketPrice:Q", title="Market price", format="$.2f"),
            ],
        )
    )

    reference_line = (
        alt.Chart(pd.DataFrame({"selected_price": [chosen_price]}))
        .mark_rule(color="#FFBF69", strokeWidth=3, strokeDash=[6, 4])
        .encode(
            x=alt.X("selected_price:Q", scale=comparison_scale),
            tooltip=[
                alt.Tooltip(
                    "selected_price:Q",
                    title="Selected Uncommon price",
                    format="$.2f",
                )
            ],
        )
    )

    st.altair_chart(
        (reference_line + rare_points).properties(height=260),
        use_container_width=True,
    )

    lowest_rare_price = illustration["marketPrice"].min()
    reversal_count = int(uncommon["marketPrice"].gt(lowest_rare_price).sum())
    uncommon_total = len(uncommon)

    st.subheader("How common was the crossover?")

    if reversal_count:
        st.markdown(
            f"Across **{selected_set}**, **{reversal_count} of {uncommon_total}** "
            f"Uncommon versions ({reversal_count / uncommon_total:.1%}) cost more "
            f"than at least one Illustration Rare. The least expensive "
            f"Illustration Rare had a market price of **\\${lowest_rare_price:.2f}**. "
            "Choosing a different dot above shows how many versions each "
            "Uncommon actually passed."
        )
    else:
        st.markdown(
            f"Across **{selected_set}**, none of the **{uncommon_total}** "
            f"Uncommon versions cost more than an Illustration Rare. "
            f"Even the least expensive Illustration Rare had a market price "
            f"of **\\${lowest_rare_price:.2f}**."
        )

    st.caption(
        "Each printing counts as one version. A crossover requires a strictly "
        "higher market price. Equal prices count as ties."
    )

    st.write(
        "One detail in the card descriptions deserves a closer look: the finish. "
        "When the card name and number stay the same, how much does the price "
        "change between a regular printing and a reverse holofoil?"
    )



#Part 3.2
st.header("Pick two cards: how much does the finish matter?")

st.write(
    "The last comparison asked whether an Uncommon card could cost more "
    "than an Illustration Rare. Here the comparison gets narrower. Take "
    "one card, keep its name, number, and rarity the same, and compare "
    "two finishes. How much more, if anything, did the shiny version cost?"
)

pair_fields = ["productId", "name", "extNumber", "extRarity"]
finish_names = ["Normal", "Reverse Holofoil"]

finish_rows = (
    set_cards.loc[
        set_cards["finish"].isin(finish_names),
        pair_fields + ["finish", "marketPrice"],
    ]
    .drop_duplicates()
)

price_counts = (
    finish_rows.groupby(pair_fields + ["finish"])["marketPrice"]
    .nunique()
    .unstack("finish")
    .reindex(columns=finish_names)
)

valid_pairs = price_counts.index[price_counts.eq(1).all(axis=1)]

paired = (
    finish_rows.pivot_table(
        index=pair_fields,
        columns="finish",
        values="marketPrice",
        aggfunc="first",
    )
    .reindex(index=valid_pairs, columns=finish_names)
    .rename(columns={"Normal": "regular", "Reverse Holofoil": "reverse"})
    .rename_axis(columns=None)
    .reset_index()
)

if len(paired) < 2:
    st.info(
        f"{selected_set} has fewer than two cards with a recorded price "
        "for both finishes."
    )
else:
    paired["productId"] = paired["productId"].astype(str)
    paired["gap_cents"] = (
        (paired["reverse"] - paired["regular"]) * 100
    ).round().astype(int)

    paired["card_label"] = (
        paired["name"] + " · #" + paired["extNumber"].astype(str)
    )
    paired = paired.sort_values(["name", "extNumber"]).reset_index(drop=True)

    median_gap = paired["gap_cents"].median()
    pair_lookup = paired.set_index("productId")

    previous_id = None
    if not uncommon.empty and not illustration.empty:
        previous_id = str(chosen["productId"])

    if previous_id in pair_lookup.index:
        default_a = previous_id
        starting_card = pair_lookup.loc[default_a, "name"]
        st.write(
            f"The {starting_card} selected above also has prices for both "
            f"finishes. It starts as Card A. Card B starts with a finish "
            f"price difference close to the median for {selected_set}."
        )
    else:
        default_a = paired.loc[paired["gap_cents"].idxmax(), "productId"]
        st.write(
            f"In {selected_set}, {len(paired)} cards have prices for both "
            "finishes. To show the range, Card A starts with the largest "
            "reverse-minus-regular price difference. Card B starts near "
            "the median difference for the set."
        )

    other_cards = paired.loc[paired["productId"].ne(default_a)].copy()
    other_cards["distance_from_median"] = (
        other_cards["gap_cents"] - median_gap
    ).abs()
    default_b = other_cards.loc[
        other_cards["distance_from_median"].idxmin(), "productId"
    ]

    key_a = f"finish_card_a_{selected_set}"
    key_b = f"finish_card_b_{selected_set}"
    context_key = f"finish_context_{selected_set}"

    if (
        key_a not in st.session_state
        or key_b not in st.session_state
        or st.session_state.get(context_key) != previous_id
    ):
        st.session_state[key_a] = default_a
        st.session_state[key_b] = default_b
        st.session_state[context_key] = previous_id

    st.subheader("Choose two cards")

    slot = st.radio(
        "Choose which card to replace, then click a dot",
        ["Card A", "Card B"],
        horizontal=True,
        key=f"finish_slot_{selected_set}",
    )

    chart_key = f"finish_scatter_{selected_set}_{slot}"

    if slot == "Card A":
        target_key, other_key = key_a, key_b
    else:
        target_key, other_key = key_b, key_a

    def update_finish_card():
        event = st.session_state.get(chart_key, {})
        points = event.get("selection", {}).get("finish_pick", [])

        if points:
            picked_id = str(points[0]["productId"])

            if picked_id in pair_lookup.index:
                if picked_id == st.session_state[other_key]:
                    st.session_state[other_key] = st.session_state[target_key]

                st.session_state[target_key] = picked_id

    card_a = st.session_state[key_a]
    card_b = st.session_state[key_b]

    scatter_data = paired.copy()
    scatter_data["selection"] = "Other cards"
    scatter_data.loc[scatter_data["productId"].eq(card_a), "selection"] = "Card A"
    scatter_data.loc[scatter_data["productId"].eq(card_b), "selection"] = "Card B"
    scatter_data["draw_order"] = (
        scatter_data["selection"].ne("Other cards").astype(int)
    )

    pick = alt.selection_point(
        name="finish_pick",
        fields=["productId"],
        on="click",
        toggle=False,
        clear=False,
    )

    st.write(
        "Each dot is one card. Its position from left to right shows the "
        "regular price. Its height shows how many cents the reverse holofoil "
        "added or saved. A dot at +10 means the reverse holofoil cost ten "
        "cents more. At zero, the two finishes cost the same."
    )

    scatter = (
        alt.Chart(scatter_data)
        .mark_circle(cursor="pointer", opacity=0.9)
        .encode(
            x=alt.X(
                "regular:Q",
                title="Regular price (USD)",
                scale=alt.Scale(zero=True),
                axis=alt.Axis(format="$~g", tickCount=6),
            ),
            y=alt.Y(
                "gap_cents:Q",
                title="Reverse holofoil minus regular price (cents)",
                scale=alt.Scale(zero=True),
                axis=alt.Axis(tickCount=6),
            ),
            color=alt.Color(
                "selection:N",
                title=None,
                scale=alt.Scale(
                    domain=["Card A", "Card B", "Other cards"],
                    range=["#55D6E8", "#FFBF69", "#81909F"],
                ),
                legend=alt.Legend(orient="top"),
            ),
            size=alt.condition(
                alt.datum.draw_order == 1,
                alt.value(190),
                alt.value(75),
            ),
            order=alt.Order("draw_order:Q", sort="ascending"),
            tooltip=[
                alt.Tooltip("card_label:N", title="Card"),
                alt.Tooltip("extRarity:N", title="Rarity"),
                alt.Tooltip("regular:Q", title="Regular", format="$.2f"),
                alt.Tooltip("reverse:Q", title="Reverse holofoil", format="$.2f"),
                alt.Tooltip("gap_cents:Q", title="Difference in cents", format="+d"),
            ],
        )
        .add_params(pick)
        .properties(height=340)
    )

    st.altair_chart(
        scatter,
        use_container_width=True,
        key=chart_key,
        on_select=update_finish_card,
        selection_mode="finish_pick",
    )

    selected_pairs = pair_lookup.loc[[card_a, card_b]].reset_index().copy()
    selected_pairs["slot"] = ["Card A", "Card B"]

    st.subheader("Two cards, four prices")

    for row in selected_pairs.itertuples(index=False):
        st.markdown(f"**{row.slot}** · {row.card_label} · {row.extRarity}")

    st.write(
        "Both rows use the same dollar scale. The longer the line, the "
        "larger the price difference between the two finishes. When the "
        "markers meet, the prices are equal."
    )

    finishes = selected_pairs.melt(
        id_vars=["slot", "card_label"],
        value_vars=["regular", "reverse"],
        var_name="finish",
        value_name="price",
    )
    finishes["finish"] = finishes["finish"].map({
        "regular": "Regular",
        "reverse": "Reverse holofoil",
    })

    row_axis = alt.Y(
        "slot:N",
        title=None,
        sort=["Card A", "Card B"],
        axis=alt.Axis(labelPadding=8),
    )
    dollar_axis = alt.X(
        "price:Q",
        title="Market price (USD)",
        scale=alt.Scale(zero=True),
        axis=alt.Axis(format="$~g", tickCount=6),
    )

    lines = (
        alt.Chart(selected_pairs)
        .mark_rule(color="#99A4B0", strokeWidth=3)
        .encode(
            y=row_axis,
            x=alt.X("regular:Q", title="Market price (USD)"),
            x2="reverse:Q",
        )
    )

    ends = (
        alt.Chart(finishes)
        .mark_point(filled=True, size=160)
        .encode(
            x=dollar_axis,
            y=row_axis,
            shape=alt.Shape(
                "finish:N",
                title=None,
                scale=alt.Scale(
                    domain=["Regular", "Reverse holofoil"],
                    range=["circle", "diamond"],
                ),
                legend=alt.Legend(orient="top"),
            ),
            color=alt.Color(
                "finish:N",
                title=None,
                scale=alt.Scale(
                    domain=["Regular", "Reverse holofoil"],
                    range=["#55D6E8", "#FFBF69"],
                ),
                legend=alt.Legend(orient="top"),
            ),
            tooltip=[
                alt.Tooltip("card_label:N", title="Card"),
                alt.Tooltip("finish:N", title="Finish"),
                alt.Tooltip("price:Q", title="Market price", format="$.2f"),
            ],
        )
    )

    st.altair_chart(
        (lines + ends).properties(height=alt.Step(70)),
        use_container_width=True,
    )

    for row in selected_pairs.itertuples(index=False):
        difference = abs(row.gap_cents)

        if row.gap_cents > 0:
            result = f"The reverse holofoil cost {difference}¢ more."
        elif row.gap_cents < 0:
            result = f"The regular printing cost {difference}¢ more."
        else:
            result = "The two finishes had the same market price."

        st.markdown(
            f"**{row.slot}** · Regular **\\${row.regular:.2f}**, "
            f"reverse holofoil **\\${row.reverse:.2f}**. {result}"
        )

    above_count = int(paired["gap_cents"].gt(0).sum())

    if median_gap > 0:
        median_text = (
            f"The median price difference was {median_gap:g}¢, "
            "with the reverse holofoil costing more."
        )
    elif median_gap < 0:
        median_text = (
            f"The median price difference was {abs(median_gap):g}¢, "
            "with the regular printing costing more."
        )
    else:
        median_text = "The median price difference was zero."

    st.markdown(
        f"Across **{selected_set}**, the reverse holofoil cost more for "
        f"**{above_count} of {len(paired)}** matched cards "
        f"({above_count / len(paired):.0%}). {median_text}"
    )



#Final
from io import BytesIO
from urllib.parse import urlparse
from urllib.request import Request, urlopen

from PIL import Image


@st.cache_data(show_spinner=False, ttl=86400)
def load_case_image(image_url):
    if not isinstance(image_url, str):
        return None

    parsed = urlparse(image_url)
    if parsed.scheme != "https" or parsed.hostname != "tcgplayer-cdn.tcgplayer.com":
        return None

    try:
        request = Request(image_url, headers={"User-Agent": "Mozilla/5.0"})
        with urlopen(request, timeout=3) as response:
            image_bytes = response.read(3_000_001)

        if len(image_bytes) > 3_000_000:
            return None

        with Image.open(BytesIO(image_bytes)) as picture:
            picture.load()
            if picture.width < 100 or picture.height <= picture.width:
                return None

        return image_bytes
    except (OSError, ValueError):
        return None


st.subheader("When an Uncommon costs more")

st.write(
    "About one in five Uncommon versions in each set cost more than at least "
    "one Illustration Rare. The name of the printing matters here. A card "
    "with a Master Ball pattern still carries its printed rarity, even when "
    "that particular version has a higher market price."
)

case_fields = [
    "set_name", "productId", "name", "extNumber", "subTypeName",
    "marketPrice", "imageUrl", "url",
]

case_uncommon = cards.loc[cards["extRarity"].eq("Uncommon"), case_fields]
case_rare = cards.loc[cards["extRarity"].eq("Illustration Rare"), case_fields]

case_pairs = case_uncommon.merge(
    case_rare,
    on="set_name",
    suffixes=("_u", "_r"),
)

case_pairs["gap_cents"] = (
    case_pairs["marketPrice_u"].mul(100).round().astype(int)
    - case_pairs["marketPrice_r"].mul(100).round().astype(int)
)

case_pairs = (
    case_pairs.loc[case_pairs["gap_cents"].gt(0)]
    .sort_values(
        ["gap_cents", "set_name", "name_u", "name_r"],
        ascending=[False, True, True, True],
    )
    .reset_index(drop=True)
)

featured = None
featured_images = None

if not case_pairs.empty:
    uncommon_candidates = case_pairs.drop_duplicates(
        ["set_name", "productId_u", "subTypeName_u"]
    )

    with st.spinner("Loading card images…"):
        for candidate in uncommon_candidates.head(16).itertuples(index=False):
            left_image = load_case_image(candidate.imageUrl_u)
            if left_image is None:
                continue

            matching_pairs = case_pairs.loc[
                case_pairs["set_name"].eq(candidate.set_name)
                & case_pairs["productId_u"].eq(candidate.productId_u)
                & case_pairs["subTypeName_u"].eq(candidate.subTypeName_u)
            ]

            for pair in matching_pairs.head(5).itertuples(index=False):
                right_image = load_case_image(pair.imageUrl_r)
                if right_image is not None:
                    featured = pair
                    featured_images = [left_image, right_image]
                    break

            if featured is not None:
                break

if featured is not None:
    st.write(
        f"One example comes from {featured.set_name}. Compare the printed "
        "rarity, the finish, and the market price on these two versions."
    )

    featured_cards = [
        (
            "Uncommon", featured.name_u, featured.extNumber_u,
            featured.subTypeName_u, featured.marketPrice_u, featured.url_u,
        ),
        (
            "Illustration Rare", featured.name_r, featured.extNumber_r,
            featured.subTypeName_r, featured.marketPrice_r, featured.url_r,
        ),
    ]

    for column, details, picture in zip(
        st.columns(2), featured_cards, featured_images
    ):
        rarity, name, number, finish, price, link = details
        with column:
            st.markdown(f"**{rarity}**")
            st.image(picture, width=190)
            st.write(name)
            st.caption(f"#{number} · {finish}")
            st.markdown(f"**\\${price:,.2f}**")
            if pd.notna(link):
                st.caption(f"[Card image and details: TCGplayer]({link})")

    st.markdown(
        f"The Uncommon **{featured.name_u}** cost "
        f"**\\${featured.gap_cents / 100:,.2f} more** than the "
        f"Illustration Rare **{featured.name_r}** in this snapshot."
    )

if not case_pairs.empty:
    st.markdown("**More examples from both sets**")

    st.write(
        "For each Uncommon printing below, the comparison card is the least "
        "expensive Illustration Rare in its set. The table shows up to three "
        "different Uncommon printings per set, starting with the largest gaps."
    )

    table_pairs = case_pairs.drop_duplicates(
        ["set_name", "productId_u", "subTypeName_u"]
    )

    if featured is not None:
        same_feature = (
            table_pairs["set_name"].eq(featured.set_name)
            & table_pairs["productId_u"].eq(featured.productId_u)
            & table_pairs["subTypeName_u"].eq(featured.subTypeName_u)
            & table_pairs["productId_r"].eq(featured.productId_r)
        )
        table_pairs = table_pairs.loc[~same_feature]

    table_pairs = (
        table_pairs.groupby("set_name", sort=False)
        .head(3)
        .sort_values(["set_name", "gap_cents"], ascending=[True, False])
    )

    case_table = pd.DataFrame({
        "Set": table_pairs["set_name"],
        "Uncommon printing": table_pairs["name_u"],
        "Finish": table_pairs["subTypeName_u"],
        "Uncommon price": table_pairs["marketPrice_u"],
        "Illustration Rare": table_pairs["name_r"],
        "IR price": table_pairs["marketPrice_r"],
        "Gap": table_pairs["gap_cents"] / 100,
    })

    st.dataframe(
        case_table,
        hide_index=True,
        use_container_width=True,
        column_config={
            "Uncommon price": st.column_config.NumberColumn(format="$%.2f"),
            "IR price": st.column_config.NumberColumn(format="$%.2f"),
            "Gap": st.column_config.NumberColumn(format="$%.2f"),
        },
    )

    st.caption(
        "Prices are from the saved TCGplayer snapshot. These examples show "
        "the upper end of the price overlap. The counts above show how often "
        "it occurred across all Uncommon versions."
    )

st.subheader("Rarity Tells Part of the Story")

st.markdown("""
A typical card version in Black Bolt or White Flare cost about 40 cents.
For the two dragons featured on the boxes, that was close to the price of
their Double Rare cards: 56 cents for Zekrom ex and 53 cents for Reshiram ex.
Their Black White Rare versions reached **\\$554.78** and **\\$432.38**.
For both dragons, the four versions appeared in the same order by rarity and by market price.
What the label alone could hardly convey was the size of the
jump. The most expensive Zekrom ex cost nearly a thousand times as much as
the least expensive one.

Across the full sets, the pattern was less predictable. In Black Bolt,
23 of 115 Uncommon versions cost more than at least one Illustration Rare.
In White Flare, 25 of 121 did. That works out to about one in five in each
set. The six examples in the table share a detail that helps explain why
the exact printing deserves a closer look: each has a Master Ball pattern.
Musharna still carried the Uncommon label, yet that printing reached
**\\$23.18**. In the same set, the Illustration Rare Beheeyem cost **\\$5.55**.

The closest comparison came from cards with the same name, number, and
rarity. Among the 70 Black Bolt cards with prices for both a regular and
a reverse holofoil printing, the reverse holofoil cost more in 66 cases.
The median difference was just **8.5 cents**. That puts the dragons'
hundreds of dollars in perspective. Throughout this price snapshot, a
different printing could mean a few extra cents for a shiny card or
hundreds of dollars for a particular version of a favorite Pokémon.
A rarity label helped readers anticipate the price. The card number,
artwork, and finish told them exactly what that price bought.
""")

#References
st.subheader("Sources and methods")

st.markdown(
    "The prices come from **TCGplayer**, distributed as CSV files by "
    "**TCGCSV**. The article uses the two saved files linked below. A row "
    "counts as one card version when it has a card number, a rarity, and a "
    "market price. Different finishes count separately. All prices are in "
    "US dollars and describe the saved snapshot."
)

repo_url = "https://github.com/Ziwanggg/is445-pokemon-final"

st.markdown(
    f"- **Black Bolt:** [CSV used in this article]"
    f"({repo_url}/blob/main/SVBlackBoltProductsAndPrices.csv) · "
    "[TCGCSV source](https://tcgcsv.com/tcgplayer/3/24325/ProductsAndPrices.csv)\n"
    f"- **White Flare:** [CSV used in this article]"
    f"({repo_url}/blob/main/SVWhiteFlareProductsAndPrices.csv) · "
    "[TCGCSV source](https://tcgcsv.com/tcgplayer/3/24326/ProductsAndPrices.csv)"
)

st.write(
    "The typical price is the median, which gives each card version equal "
    "weight. The top 10% cutoff is the 90th percentile within each set. "
    "The finish comparison includes only products with a recorded price "
    "for both Normal and Reverse Holofoil. These data show how prices "
    "differed across versions. They do not measure sales volume or explain "
    "why a buyer chose a particular card."
)