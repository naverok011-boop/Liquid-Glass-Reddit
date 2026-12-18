import pathlib
import sys

ROOT = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else ".")


def read(rel):
    return (ROOT / rel).read_text(encoding="utf-8")


def write(rel, text):
    (ROOT / rel).write_text(text, encoding="utf-8")
    print("patched", rel)


def replace_once(rel, old, new):
    s = read(rel)
    assert s.count(old) == 1, f"anchor problem in {rel}: {old[:70]!r} ({s.count(old)}x)"
    write(rel, s.replace(old, new, 1))


# 1. Drawables for icons without an existing resource.
VECTOR = """<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="24dp"
    android:height="24dp"
    android:viewportWidth="24"
    android:viewportHeight="24">
    <path
        android:fillColor="#FF000000"
        android:pathData="{path}" />
</vector>
"""
D = "app/src/main/res/drawable/"
write(D + "ic_liquid_menu.xml", VECTOR.replace("{path}", "M3,6h18v2H3zM3,11h18v2H3zM3,16h18v2H3z"))


# 2. Layout.
XML = "app/src/main/res/layout/app_bar_main.xml"
s = read(XML)

# 2a. Top row: only the top-left menu and the top-right create button.
start = s.index("    <!-- Floating glass buttons at the top: search and profile. -->")
end = s.index("    </LinearLayout>\n", start) + len("    </LinearLayout>\n")


def glass_frame(btn_id, icon, hit_id, margin_start):
    return f"""        <FrameLayout
            android:layout_width="48dp"
            android:layout_height="48dp"
            android:layout_marginStart="{margin_start}dp">

            <com.matrix.prismal.PrismalIconButton
                android:id="@+id/{btn_id}"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                app:pib_blurRadius="2.5"
                app:pib_iconPadding="12dp"
                app:pib_iconSrc="@drawable/{icon}"
                app:pib_iconTint="@color/liquid_glass_icon"
                app:pib_pressScale="0.85" />

            <View
                android:id="@+id/{hit_id}"
                android:layout_width="match_parent"
                android:layout_height="match_parent"
                android:background="@android:color/transparent"
                android:clickable="true"
                android:focusable="true" />
        </FrameLayout>
"""


top_block = (
    "    <!-- Top-left glass menu button. -->\n"
    "    <FrameLayout\n"
    "        android:layout_width=\"48dp\"\n"
    "        android:layout_height=\"48dp\"\n"
    "        android:layout_gravity=\"top|start\"\n"
    "        android:layout_marginStart=\"12dp\"\n"
    "        android:layout_marginTop=\"6dp\">\n\n"
    "        <com.matrix.prismal.PrismalIconButton\n"
    "            android:layout_width=\"match_parent\"\n"
    "            android:layout_height=\"match_parent\"\n"
    "            app:pib_blurRadius=\"2.5\"\n"
    "            app:pib_iconPadding=\"12dp\"\n"
    "            app:pib_iconSrc=\"@drawable/ic_liquid_menu\"\n"
    "            app:pib_iconTint=\"@color/liquid_glass_icon\"\n"
    "            app:pib_pressScale=\"0.85\" />\n\n"
    "        <View\n"
    "            android:id=\"@+id/liquid_hit_menu\"\n"
    "            android:layout_width=\"match_parent\"\n"
    "            android:layout_height=\"match_parent\"\n"
    "            android:background=\"@android:color/transparent\"\n"
    "            android:clickable=\"true\"\n"
    "            android:focusable=\"true\" />\n"
    "    </FrameLayout>\n\n"
    "    <!-- Top-right glass button: create a post. -->\n"
    "    <LinearLayout\n"
    "        android:id=\"@+id/liquid_top_right\"\n"
    "        android:layout_width=\"wrap_content\"\n"
    "        android:layout_height=\"wrap_content\"\n"
    "        android:layout_gravity=\"top|end\"\n"
    "        android:layout_marginTop=\"6dp\"\n"
    "        android:layout_marginEnd=\"12dp\"\n"
    "        android:orientation=\"horizontal\">\n\n"
    + glass_frame("liquid_btn_create", "ic_add_day_night_24dp", "liquid_hit_create", 0)
    + "    </LinearLayout>\n"
)

# 2a-2. Categories: move the tab strip out of the app bar into a glass capsule at top centre.
tab_start = s.index("        <com.google.android.material.tabs.TabLayout")
tab_end = s.index("/>\n", tab_start) + len("/>\n")
categories_block = (
    "    <!-- Top centre: categories in a glass capsule, scrollable. -->\n"
    "    <FrameLayout\n"
    "        android:layout_width=\"match_parent\"\n"
    "        android:layout_height=\"48dp\"\n"
    "        android:layout_gravity=\"top\"\n"
    "        android:layout_marginTop=\"6dp\"\n"
    "        android:layout_marginStart=\"72dp\"\n"
    "        android:layout_marginEnd=\"72dp\">\n\n"
    "        <com.matrix.prismal.PrismalFrameLayout\n"
    "            android:layout_width=\"match_parent\"\n"
    "            android:layout_height=\"match_parent\"\n"
    "            app:pfl_cornerRadius=\"24dp\" />\n\n"
    "        <com.google.android.material.tabs.TabLayout\n"
    "            android:id=\"@+id/tab_layout_main_activity\"\n"
    "            android:layout_width=\"match_parent\"\n"
    "            android:layout_height=\"match_parent\"\n"
    "            app:tabMode=\"scrollable\"\n"
    "            app:tabGravity=\"start\"\n"
    "            app:tabIndicatorHeight=\"3dp\"\n"
    "            app:tabRippleColor=\"?attr/colorControlHighlight\"\n"
    "            app:tabUnboundedRipple=\"false\" />\n"
    "    </FrameLayout>\n\n"
)
s = s[:tab_start] + s[tab_end:start] + top_block + categories_block + s[end:]

# 2b. Bottom: tab bar (Home, Inbox, Profile) and a separate round search button beside it.
bar_id = s.index('android:id="@+id/liquid_nav_bar"')
bar_start = s.rindex("    <com.matrix.prismal.PrismalTabBar", 0, bar_id)
bar_end = s.index("/>\n", bar_id) + len("/>\n")
nav_block = (
    "    <!-- Bottom: glass tab bar (Home, Inbox, Profile) and a separate glass search button. -->\n"
    "    <LinearLayout\n"
    "        android:id=\"@+id/liquid_nav_container\"\n"
    "        android:layout_width=\"match_parent\"\n"
    "        android:layout_height=\"wrap_content\"\n"
    "        android:layout_gravity=\"bottom\"\n"
    "        android:layout_marginStart=\"16dp\"\n"
    "        android:layout_marginEnd=\"16dp\"\n"
    "        android:layout_marginBottom=\"16dp\"\n"
    "        android:gravity=\"center_vertical\"\n"
    "        android:orientation=\"horizontal\">\n\n"
    "        <com.matrix.prismal.PrismalTabBar\n"
    "            android:id=\"@+id/liquid_nav_bar\"\n"
    "            android:layout_width=\"0dp\"\n"
    "            android:layout_height=\"wrap_content\"\n"
    "            android:layout_weight=\"1\" />\n\n"
    "        <FrameLayout\n"
    "            android:layout_width=\"64dp\"\n"
    "            android:layout_height=\"64dp\"\n"
    "            android:layout_marginStart=\"10dp\">\n\n"
    "            <com.matrix.prismal.PrismalIconButton\n"
    "                android:id=\"@+id/liquid_btn_search_nav\"\n"
    "                android:layout_width=\"match_parent\"\n"
    "                android:layout_height=\"match_parent\"\n"
    "                app:pib_blurRadius=\"2.5\"\n"
    "                app:pib_iconPadding=\"18dp\"\n"
    "                app:pib_iconSrc=\"@drawable/ic_search_day_night_24dp\"\n"
    "                app:pib_iconTint=\"@color/liquid_glass_icon\"\n"
    "                app:pib_pressScale=\"0.85\" />\n\n"
    "            <View\n"
    "                android:id=\"@+id/liquid_hit_search_nav\"\n"
    "                android:layout_width=\"match_parent\"\n"
    "                android:layout_height=\"match_parent\"\n"
    "                android:background=\"@android:color/transparent\"\n"
    "                android:clickable=\"true\"\n"
    "                android:focusable=\"true\" />\n"
    "        </FrameLayout>\n"
    "    </LinearLayout>\n"
)
s = s[:bar_start] + nav_block + s[bar_end:]
write(XML, s)


# 3. NavigationWrapper: keep the fixed tabs.
NW = "app/src/main/java/ml/docilealligator/infinityforreddit/customviews/NavigationWrapper.java"
replace_once(NW,
    "    private void rebuildLiquidGlassTabs(int... imageResources) {\n        if (liquidGlassBar == null) {\n",
    "    private boolean liquidGlassFixed;\n\n"
    "    public void useFixedLiquidGlassTabs() {\n        liquidGlassFixed = true;\n    }\n\n"
    "    private void rebuildLiquidGlassTabs(int... imageResources) {\n"
    "        if (liquidGlassBar == null || liquidGlassFixed) {\n")


# 4. MainActivity.
MA = "app/src/main/java/ml/docilealligator/infinityforreddit/activities/MainActivity.java"
s = read(MA)
start = s.index("        navigationWrapper.attachLiquidGlassBar(findViewById(R.id.liquid_nav_bar));")
end = s.index("        // Track AppBar collapsed/expanded state", start)
s = s[:start] + """        navigationWrapper.attachLiquidGlassBar(findViewById(R.id.liquid_nav_bar));
        navigationWrapper.useFixedLiquidGlassTabs();

        // Bottom tab bar: Home, Inbox, Profile.
        PrismalTabBar liquidNav = findViewById(R.id.liquid_nav_bar);
        liquidNav.clearTabs();
        liquidNav.addTab(R.drawable.ic_home_day_night_24dp, "");
        liquidNav.addTab(R.drawable.ic_inbox_day_night_24dp, "");
        liquidNav.addTab(R.drawable.ic_user_day_night_24dp, "");
        liquidNav.setOnTabSelectedListener(index -> {
            if (index == 0) {
                binding.includedAppBar.viewPagerMainActivity.setCurrentItem(0, true);
            } else if (index == 1) {
                startActivity(new Intent(this, InboxActivity.class));
            } else {
                Intent intent = new Intent(this, ViewUserDetailActivity.class);
                intent.putExtra(ViewUserDetailActivity.EXTRA_USER_NAME_KEY, accountName);
                startActivity(intent);
            }
            return kotlin.Unit.INSTANCE;
        });

        // Separate search button next to the tab bar.
        findViewById(R.id.liquid_hit_search_nav).setOnClickListener(v ->
                binding.includedAppBar.toolbar.getMenu().performIdentifierAction(
                        R.id.action_search_main_activity, 0));

        // Top-left menu opens the drawer (settings and the rest).
        findViewById(R.id.liquid_hit_menu).setOnClickListener(v ->
                binding.drawerLayout.openDrawer(Gravity.START));

        // Top-right create post.
        findViewById(R.id.liquid_hit_create).setOnClickListener(v -> {
            PostTypeBottomSheetFragment postTypeBottomSheetFragment = new PostTypeBottomSheetFragment();
            postTypeBottomSheetFragment.show(getSupportFragmentManager(), postTypeBottomSheetFragment.getTag());
        });

""" + s[end:]

s = s.replace("R.id.liquid_top_actions", "R.id.liquid_top_right")
s = s.replace("import com.matrix.prismal.PrismalIconButton;\n", "import com.matrix.prismal.PrismalTabBar;\n", 1)

# The insets code moves the bottom container, not the tab bar inside it.
s = s.replace("findViewById(R.id.liquid_nav_bar).getLayoutParams();", "findViewById(R.id.liquid_nav_container).getLayoutParams();")
s = s.replace("findViewById(R.id.liquid_nav_bar).setLayoutParams(navLp);", "findViewById(R.id.liquid_nav_container).setLayoutParams(navLp);")

# Hide the whole toolbar: the categories tab strip now lives in the floating capsule.
old_setsupport = "        setSupportActionBar(binding.includedAppBar.toolbar);\n"
assert s.count(old_setsupport) == 1, "setSupportActionBar anchor"
s = s.replace(old_setsupport, old_setsupport + """        // The top toolbar is removed: the menu, create and categories float on their own.
        binding.includedAppBar.toolbar.setVisibility(View.GONE);
""", 1)
write(MA, s)
print("done")
