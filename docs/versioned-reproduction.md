# Reproducción por versión y procedencia de pruebas

Las evidencias corresponden a código y alcance de prueba específicos. La colección actual puede haber cambiado respecto a una corrida histórica por correcciones de oráculo, protección o diagnóstico; no sustituir una versión anterior con código actual y afirmar que fue la misma prueba. Este documento registra los archivos de entrega exactos conservados de forma privada y sus SHA-256. No contiene rutas del equipo, perfiles de navegador ni contraseñas.

## Bases y deltas verificables de Windows

Cada delta es sólo fuente, con manifiesto interno de archivos y README/argumentos de selección en entregas que los requieran. Se aplica a una copia independiente verificando previamente SHA-256 y procedencia; no sobre un perfil/sesión personal ni copiando cookies. No ejecutar automáticamente los comandos históricos sin autorización actual y un cambio que motive regresión. Las evidencias son JUnit/console de ejecución saneadas, no sustituyen el contenido de pruebas.

| Versión | Nombre de artefacto preservado | SHA-256 | Alcance real |
|---|---|---|---|
| V2 base | automation-exercise-qa-portfolio_checkpoint-v2_2026-12-23.zip | 8c40d77e718b8aee351bbfcd61b4ed6f2133f3f125111dc25af85dbcdf6130fd | Búsqueda API corregida y guard CMP |
| V3 ACL | windows-recovery-acl-candidate-v3.zip | 9aa5ae66c50523d3c4e4986e55a42cc7af8b79dfd342bd5a0d32c46d3c50684d | 6/6 probe nativo y 7/7 API propia |
| V4 base | automation-exercise-qa-portfolio_checkpoint-v4_2026-12-23.zip | ded5e283963f9978ea9c3d4680a6f4e1e4989f59781dc088c9e4937ba84b6a7f | Base preservada antes de opt-in consentimiento |
| V5 | windows-consent-optin-candidate-v5.zip | 7872f65620adf687741b6feac288ebc9d7741d72d86daf39127d6a7276d1c2dc | UI001 omitido antes de sitio |
| V6 | windows-consent-profile-normalization-v6-safe.zip | 36519b64200bb506f87176f1780062202adb4c7c3f57a39ccb637d4555e0c7d1 | UI001 real PASS |
| V7 | windows-readonly-navigation-batch-v7.zip | b17b0ddc338dc440dfaf53ba1d574ca85277a6adaed67d9fce0f17eadca0f15b | UI002/003/004/005/006/008 reales |
| V8 | windows-readonly-named-groups-v8.zip | 4767ca604fd4c1dea0c12f80b18e5f21561083ad0efdda7898fb5d710932be01 | Grupos A/B de catálogo y superficie |
| V9 | windows-ui019-detail-diagnostic-v9.zip | 9f436c91b1298e8e351c437b78075771917fb81725b97facb3262eabaf8acb8e | Retest focal UI019 reprodujo diferencia de texto y D original |
| V9C | windows-search-label-diagnostic-v9c.zip | cab11c0cb5d402ae2b06598e056c4de0f43d0e4344715e25c27d11fdfc4025ba | Búsqueda exacta y diagnóstico |
| V10 | windows-filter-heading-diagnostic-v10.zip | 8c6ff5a9c491cc753d99da7f541bffbac8029fc39dfec53575dab1b7dff3371b | Marcas, categorías y detalle pendientes |
| V10C | windows-search-pending-scope-v10c.zip | 36203f948225160e458f4bfe6dc070b821ba24777039b24e7400c3e94385d5f7 | Selección pendiente de búsquedas |
| V11 | windows-category-heading-semantic-v11.zip | 5e7fa8ba95a58cc9b4966b212d2dc6d4079f9617fb6a9d2ea070f7a2e78fd7bf | UI035/036–038 criterio semántico de categoría y ruta |
| V11D | windows-category-saree-and-search-pending-v11d.zip | d3c6d4f236f674d667802c5aedda9a97a4da9a467c6a9cf8f36d2780d1dfa78e | UI034 retest corregido y últimas búsquedas |

| V13 | windows-negative-auth-v13-final-readonly-base.zip | 21aff60dc35eff952e072767678a107e8b113d24c49b6f07614449291bdb9035 | Gate exacto, auditoría HOLD sin tráfico |
| V14 | windows-negative-auth-native-validity-v14.zip | eb8a592926614b2a715d214625fca39eed9ec9eb79416cb40e90b7d96e72ccf2 | Native constraints, auditoría HOLD sin tráfico |
| V15 | windows-negative-auth-value-controls-v15.zip | 9dab4b69e94bc7ff83040675f7616afa110b568a4d9222ddd280c49d94d67e2c | Exact synthetic values, un intento bloqueado + 5 omitidos |
| V16 | windows-negative-auth-stages-v16.zip | 93fc2164cb6d40b5d3c3ff10604f139e5cc755cab782966da1276e60d7c5524b | Candidato de diagnóstico de etapa, no ejecutado |
| V16 probe | windows-auth-surface-readonly-probe-v16.zip | 670fe8bc409989d780581d9bc37befb485684b9bc1200187f03fb1f40d0abbc5 | Inspección real separada, no equivale caso aprobado |
| V17 | windows-negative-auth-split-v17.zip | a82598c006cec8f3e6011b499496d29d9b2e04624db21bce2c2791f7135550f2 | Gate 1/3/2 y verificación hidden form_type; UI010–015 6 PASS reales en tres runs separados |
| Guest V15 | windows-guest-cart-v15-native-source.zip | 7bfb14ecba103c1c4c3f91f4da176feac754d918c7f5629daf3379fd94b40f18 | Candidato aislado, sin ejecución |
| Guest V16 | windows-guest-cart-modal-v16.zip | 09bbbd310a57a0669b60e86a920e5a61901ddbf025b5dda51c628a4f6dccb76f | Candidato modal; ejecución real V16 cantidades 4/4 y retiro comprobado |

| Guest V18 | windows-guest-cart-pending-v18.zip | fb07f8793a150e7a4da486fb8ae54eb654b1c5131c3b8df51746c174ba86a5c1 | Retira 047–050 reales, deja grupos pendientes exactos; UI051 HOLD con perfil retenido |

| Recovery V19 | windows-ui051-retained-recovery-v19.zip | 2477bdc88f06b311b6f90186c35d2c6a3d870bb77345bf25a1d0f664aa5229f8 | Candidato recuperación de mismo perfil UI051; V20 posterior la ejecutó y cerró |

| Recovery V20 | windows-ui051-recovery-native-remove-v20.zip | 14b00703aa7a8a669b53799c27b9b284f1d7d3f6dd9b4336de1a684077cac79b | Exact unique native remove; recuperación real y retiro perfil confirmado, no UI051 PASS |

| Guest V23 | windows-guest-independent-global-v23.zip | 19c4a69c351fd821d37f5e2f63ae86bf3ff7923aa6b82fd1aee3eda275462d97 | Guard global y grupos independientes |
| Guest V24 | windows-guest-exact-owned-quantity-v24.zip | 21448584533c7abe65662eaa95286f1a28705a10a924f938bc1e286425742159 | Cantidad propia exacta; UI053 PASS real |
| Guest V26 | windows-guest-pending-after053-v26.zip | 66c69f50a8276ec48ffc8bdbb36d8114b32bfaca76e92f570867524818f74e1e | Retira UI053; UI055 PASS real, 057–058 pendiente |

| Modal V25 | windows-cart-modal-diagnostic-v25.zip | 46d5cb372c528e928565fa024d984ade574d38c1513b7b241268d6f497efa9f1 | Static diagnostic actual no new case; exact observed control |
| Guest V27 | windows-guest-modal-close-v27.zip | 10cffe3ce84b7d43288b186fc2f891ec21d5b974a52c7349f0a6ba9c51718f91 | Candidato modal corrected retest, no live yet |

| Guest V28 | windows-guest-modal-exact-route-v28.zip | b10f724123fafaf4a571b204a882c76abb5112f8c05ba16529d9b758f18da930 | Modal pre-click exact latest ID/pending transition; UI051 corrected real FAIL, limpieza confirmada |

| Guest V29 | windows-guest-distinct-pending-v29.zip | 06a7cd4a9619213434d8a6852bd10ac3fc390f6e70d17f6f0f1c295a60351890 | Retira 051 FAIL; 052/054/056 PASS reales |
| Guest V30 | windows-guest-invitation-native-v30.zip | 21e72fcf021ec1344c89c5431af9d5e6f64b3b0a17450af863650fc9810e1836 | Candidato invitación exacta; V32 intento bloqueado |
| UI051 diagnostic V31 | windows-ui051-second-product-diagnostic-v31.zip | d812af96c0377cbe3ef8b4e1ff5f97df3646eca6e2dd6e26e2c2d56dfc003808 | Diagnóstico real reproduce whitespace, números iguales; sin regrade |

| UI051 semantic V33 | windows-ui051-semantic-cart-v33.zip | 67eaaae5e48e48d15e2e8c89230da65370f65710cb203e63d4a1f7e944dbef78 | Candidato criterio TC12 full whitespace, exact números e identidad |

| Guest V32 | windows-guest-invitation-post-native-v32.zip | 054800d6718bcafd5103af9acd5e706119aac37e32e6c0fff9de22239c020d3c | UI057 HOLD antes de proceed; 058 no run |
| Recovery V34 | windows-ui057-retained-recovery-v34.zip | 8d85901ce45850ee2cec702e7a77408838b84188961e97949d7ad7d63ffd5177 | Candidato recuperación mismo perfil UI057 |
| Recovery V35 | windows-ui057-recovery-metadata-v35.zip | 36e99b664315115fe1c747b90f2d86a38fa9411a01d12a4f207baad665485266 | Candidato metadata control durante retiro propio |

Las rutas del repositorio de evidencias contienen los README de ejecución con versión, comando, selección, runtime y SHA de fuente. Ver [informe](quality-report.md) para el estado actual y [trazabilidad UI](ui-traceability.csv) para los IDs históricos preservados. La base V1 se conservó como ZIP con los hashes de sus commits históricos, pero los objetos Git locales originales no sobrevivieron la suspensión del entorno; no se reconstruyeron commits, autores o tiempos. El historial posterior empieza en la restauración real V2 y se conserva en bundle privado, sin publicar por este procedimiento.

## Reproducción actual versus histórica

1. Instalar dependencias fijadas y ejecutar `python -m pip check`, colección Pytest y pruebas offline según README. No es una aprobación externa.
2. Para un run remoto legítimo, seleccionar únicamente el alcance de lectura o estado propio explícitamente autorizado, con presupuesto y guardas. La suite no autoriza automáticamente consentimiento ni efectos; si una selección ya fue ejecutada, no repetirla sólo para acumular aprobaciones. Los nombres de grupos retirados del ámbito actual pueden existir en versiones históricas verificadas, no necesariamente en las opciones actuales.
3. No utilizar credenciales reales, browser habitual, ni guardar perfil/cookies/storage. Si un caso de estado propio queda incierto, conservar localmente recuperación privada y no iniciar otra prueba hasta resolver el efecto. Nunca comprar, enviar contacto/reseña/suscripción o activar Place Order.
4. Subir a GitHub sólo después de autorización y revisión de contenido. CI hospedado aún no ha sido ejecutado; un run de local shell o una colección no acredita CI remoto. Conservar enlace/commit/veredicto del run real al existir.

| UI051 semantic V36 | windows-ui051-id2-only-semantic-v36.zip | 8ea3d3c904b5df54f6176c3ec103e3a11bb62e6d78e75dede0f91921dfe17d6e | ID2 sólo whitespace, ID1 strict; 1 PASS, sin diferencia raw en ese run |
| Own UI V37 | windows-own-ui-v37-exact-source.zip | 98c6cd32696c049ed048a32bbb2abcb7211b09b6b0ead63063126bdd6cbfdca9 | Fuente integrada para auditoría; no ejecución por sí misma |
| Own UI V38 | windows-own-ui-v38-exact-surface.zip | 5dc0191eaccfa5f9558685f6927cb47b199558bfd277669fb9a18fa34e4cdfe9 | Ruta y formulario exactos, prefill bool, pre/post dual404; 46 checks locales |

El árbol actual conserva un inventario futuro de regresión exclusivamente lectura en `support/reproduction_groups.py`: cinco grupos exactos de ocho, independientes de los grupos de continuación retirados. Para una futura ejecución autorizada, obtener los ocho node IDs en su orden, solicitar autorización explícita de consentimiento de perfil temporal, ejecutar con `--live --allow-qa-consent --qa-regression-group NOMBRE --max-live-cases 8 -x --strict-browser` y los nodos exactos; nunca añadir `--allow-write`. No se ejecutó esta regresión contra el sitio. Los grupos negativos y guest históricos no se readmiten automáticamente; UI057/058 bloqueados por asociación de control no demostrada.

## Continuación de identidad y recuperación local
Los artefactos históricos se mantienen en el bundle privado, con evidencia de versiones y cambios. No reutilizar un helper de recuperación fuera de su copia exacta y de su única evidencia autorizada.

| Versión | ZIP fuente histórico | SHA256 |
|---|---|---|
| V39 | windows-own-ui-v39-identity-candidate.zip | 6593f790ebe491689c6b0164d579ae9696e147cfb8e0cceae17129d8fa397831 |
| V40 | windows-own-ui-v40-identity-postcondition.zip | 79c81fcd7f20e6c789e7d67d5a18d8f0c54369a8e153afc34a387627563e681a |
| V42-R | windows-ui062-inert-recovery-v42.zip | dfaadf3ff9713fab71ccbddb703744babe1573a4dd1eeaee65d2a5190d1198d5 |
| V43-R | windows-ui062-inert-stage-v43-source.zip | 95bf407384b29f8939f519f471951aba9edff812196927fe3bc31a2b1c5d26fd |
| V44-R | windows-ui062-inert-source-pin-v44.zip | bbc315e35d1fb175e44e44063133d5eadfb5f215a16f69520b152b4a0c3de0c5 |
| V43-P | windows-own-ui-v43-preflight-split.zip | 4fc24f23f321c74c9ec93da8a2b7cd7344f641a18160c40d782ed4005877a41c |

V40 verificó 060/061, 062 quedó bloqueado en preflight y 063 no run. V42-R y V43-R preservaron recursos locales; el diagnóstico acotado demostró fallo de transcripción del SHA, no fallo ACL. V44-R corrigió dos caracteres, manteniendo validación completa; el pin histórico exacto se conserva en rama V40 y el árbol integrado actual debe rechazar ese mecanismo si no coincide con los bytes originales. V43-P es una corrección de preflight previa a crear registro privado y separa 062/063; ejecutar únicamente con autorización, sin efectos pendientes, y con guard global. Nunca reutilizar una evidencia antigua para retirar otro registro o perfil.

| Checkout V45 | windows-own-ui-v45-checkout-split.zip | 0b36cc6758151818a5ed3fd521754de47c64adbb2470edab7364e1f81abfa847 | 064/065 separados, no click si enlace de checkout no verificable; sólo limpieza propia si ausencia de dispatch conocida |
| Checkout V46 | windows-own-ui-v46-exact-cart-cleanup.zip | 32aa9d422e49a2111c483918544dd1138ff84590eaae754c0e91637361f44018 | Ruta exacta y header propia durante open/remove/empty, logout limitado a carrito comprobado vacío, 74 checks locales |

UI066 no queda habilitado en esta continuación: el diagnóstico real UI059 comprobó nombres de campos nativos, pero no el valor esperado de form_type de la segunda etapa; no se presume ni se fuerza creación. UI058 tampoco queda habilitado debido al control de invitación no verificado; UI057 conserva su bloqueo y la recuperación V35.

## Cierre
El árbol entregado retira grupos de continuación stateful y rechaza escrituras live; no es autorización para repetir pruebas antiguas. Los casos con efecto mantienen implementación y evidencias históricas para estudio, con revisión nueva necesaria para revalidar. Consulte [SHA-256 del código actual](current-source-sha256.txt) y [recibo final independiente](../evidence/windows-final-qa-closure/README.md). El manifiesto histórico api-sql-final-sha256.txt corresponde al corte API/SQL anterior y no se modifica retrospectivamente. El current source manifest es integridad de archivos, no equivale a aprobación funcional.
