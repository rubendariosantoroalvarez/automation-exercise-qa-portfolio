"""Future explicit read-only regression, never selected by default or current continuation."""

REPRO_GROUPS = {'regression_navigation': ('tests/ui/test_navigation.py::test_ui_001_home_heading',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-002-products]',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-003-empty-cart]',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-004-login]',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-005-test-cases]',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-006-api-docs]',
                           'tests/ui/test_navigation.py::test_navigation_from_home[UI-007-contact-form-read-only]',
                           'tests/ui/test_navigation.py::test_ui_008_featured_product_matches_detail'),
 'regression_forms_catalog': ('tests/ui/test_auth_validation.py::test_ui_009_login_and_signup_forms',
                              'tests/ui/test_catalog.py::test_ui_016_catalog_contains_valid_cards',
                              'tests/ui/test_catalog.py::test_ui_017_product_links_are_unique',
                              'tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-018-first-product]',
                              'tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-019-second-product]',
                              'tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-020-third-product]',
                              'tests/ui/test_catalog.py::test_detail_matches_listing_and_required_attributes[UI-021-fourth-product]',
                              'tests/ui/test_catalog.py::test_ui_022_default_quantity'),
 'regression_review_search_a': ('tests/ui/test_catalog.py::test_ui_023_review_form_surface',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-024-blue-top]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-025-men-tshirt]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-026-sleeveless-dress]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-027-winter-top]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-028-summer-white-top]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-029-fancy-green-top]',
                                'tests/ui/test_search_filters.py::test_search_known_product[UI-030-case-insensitive]'),
 'regression_search_categories': ('tests/ui/test_search_filters.py::test_ui_031_search_nonexistent',
                                  'tests/ui/test_search_filters.py::test_categories[UI-032-women-dress]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-033-women-tops]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-034-women-saree]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-035-men-tshirts]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-036-men-jeans]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-037-kids-dress]',
                                  'tests/ui/test_search_filters.py::test_categories[UI-038-kids-tops]'),
 'regression_brands': ('tests/ui/test_search_filters.py::test_brands[UI-039-polo]',
                       'tests/ui/test_search_filters.py::test_brands[UI-040-hm]',
                       'tests/ui/test_search_filters.py::test_brands[UI-041-madame]',
                       'tests/ui/test_search_filters.py::test_brands[UI-042-mast-harbour]',
                       'tests/ui/test_search_filters.py::test_brands[UI-043-babyhug]',
                       'tests/ui/test_search_filters.py::test_brands[UI-044-allen-solly-junior]',
                       'tests/ui/test_search_filters.py::test_brands[UI-045-kookie-kids]',
                       'tests/ui/test_search_filters.py::test_brands[UI-046-biba]')}


def prepare_reproduction_root(group,admission,visit):
    if group not in REPRO_GROUPS:raise ValueError("Unknown regression group")
    if group!="regression_navigation" and admission==1:
        visit("/")
        return True
    return False
