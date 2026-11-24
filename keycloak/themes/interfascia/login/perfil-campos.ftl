<#--
  Campos del perfil de usuario, compartidos por el registro y por el primer
  ingreso con Google. Las opciones salen del perfil del realm; las listas de
  acá solo cubren el caso en que el atributo todavía no las trae.
-->
<#assign attrs = {}>
<#list profile.attributes as a>
    <#assign attrs = attrs + {a.name: a}>
</#list>

<#assign departamentos = ["Artigas", "Canelones", "Cerro Largo", "Colonia", "Durazno", "Flores", "Florida", "Lavalleja", "Maldonado", "Montevideo", "Paysandú", "Río Negro", "Rivera", "Rocha", "Salto", "San José", "Soriano", "Tacuarembó", "Treinta y Tres"]>
<#assign institucionesOpciones = ["UTEC", "UDELAR", "CURE", "UTU", "ANII", "Otra"]>
<#assign rolesOpciones = ["Gestor/a de innovación", "Investigador/a", "Emprendedor/a / Empresario/a", "Otros"]>

<#function opciones attribute>
    <#if attribute?? && attribute.validators?? && attribute.validators.options?? && attribute.validators.options.options??>
        <#return attribute.validators.options.options>
    </#if>
    <#return []>
</#function>

<#function valoresDe attribute>
    <#assign lista = []>
    <#if attribute?? && attribute.values??>
        <#list attribute.values as valor>
            <#if valor?has_content>
                <#assign lista = lista + [valor]>
            </#if>
        </#list>
    </#if>
    <#if !lista?has_content>
        <#assign lista = [""]>
    </#if>
    <#return lista>
</#function>

<#macro fieldError name>
    <#if messagesPerField.existsError(name)>
        <span id="input-error-${name}" class="ifx-field__error" aria-live="polite">
            ${kcSanitize(messagesPerField.get(name))?no_esc}
        </span>
    </#if>
</#macro>

<#macro textField name type="text" required=false autocomplete="" soloLectura=false>
    <#assign attribute = attrs[name]!>
    <#assign isRequired = required>
    <#assign value = "">
    <#assign readOnly = soloLectura>
    <#assign auto = autocomplete>
    <#if attrs[name]??>
        <#assign isRequired = attribute.required!required>
        <#assign value = attribute.value!''>
        <#assign readOnly = soloLectura || (attribute.readOnly!false)>
        <#if attribute.autocomplete?? && !auto?has_content>
            <#assign auto = attribute.autocomplete>
        </#if>
    </#if>
    <div class="ifx-field ifx-field--compact">
        <label for="${name}">${msg(name)}<#if isRequired>*</#if></label>
        <input id="${name}" name="${name}" type="${type}" value="${value}"
               <#if auto?has_content>autocomplete="${auto}"</#if>
               <#if isRequired>required</#if>
               <#if readOnly>readonly</#if>
               aria-invalid="<#if messagesPerField.existsError(name)>true</#if>" />
        <@fieldError name/>
    </div>
</#macro>

<#macro selectField name placeholderKey required=true fallback="">
    <#assign attribute = attrs[name]!>
    <#assign valor = "">
    <#assign isRequired = required>
    <#assign opts = fallback?is_sequence?then(fallback, [])>
    <#if attrs[name]??>
        <#assign valor = attribute.value!''>
        <#assign isRequired = attribute.required!required>
        <#assign desdePerfil = opciones(attribute)>
        <#if desdePerfil?has_content>
            <#assign opts = desdePerfil>
        </#if>
    </#if>
    <div class="ifx-field ifx-field--compact">
        <label for="${name}">${msg(name)}<#if isRequired>*</#if></label>
        <select id="${name}" name="${name}" <#if isRequired>required</#if>
                aria-invalid="<#if messagesPerField.existsError(name)>true</#if>">
            <option value="" disabled <#if !valor?has_content>selected</#if>>${msg(placeholderKey)}</option>
            <#list opts as opcion>
                <option value="${opcion}" <#if opcion == valor>selected</#if>>${opcion}</option>
            </#list>
        </select>
        <@fieldError name/>
    </div>
</#macro>

<#-- Select con botón "+" para agregar más valores (atributos multivaluados) -->
<#macro addableSelect name placeholderKey required=true fallback="">
    <#assign attribute = attrs[name]!>
    <#assign isRequired = required>
    <#assign opts = fallback?is_sequence?then(fallback, [])>
    <#assign valores = [""]>
    <#if attrs[name]??>
        <#assign isRequired = attribute.required!required>
        <#assign desdePerfil = opciones(attribute)>
        <#if desdePerfil?has_content>
            <#assign opts = desdePerfil>
        </#if>
        <#assign valores = valoresDe(attribute)>
    </#if>
    <div class="ifx-field ifx-field--compact" data-addable-select <#if isRequired>data-required="true"</#if>>
        <label for="${name}-0">${msg(name)}<#if isRequired>*</#if></label>
        <#list valores as valor>
            <div class="ifx-addable__row">
                <select id="${name}-${valor?index}" name="${name}"
                        <#if isRequired && valor?is_first>required</#if>
                        aria-invalid="<#if messagesPerField.existsError(name)>true</#if>">
                    <option value="" disabled <#if !valor?has_content>selected</#if>>${msg(placeholderKey)}</option>
                    <#list opts as opcion>
                        <option value="${opcion}" <#if opcion == valor>selected</#if>>${opcion}</option>
                    </#list>
                </select>
                <button type="button" class="ifx-addable__remove" aria-label="${msg('quitarSeleccion')}" <#if !valor?has_content && valores?size == 1>hidden</#if>>×</button>
                <button type="button" class="ifx-addable__add" aria-label="${msg('agregarOtro')}">+</button>
            </div>
        </#list>
        <@fieldError name/>
    </div>
</#macro>

<#macro perfilOtroField>
    <#assign valorPerfil = (attrs.perfil.value)!''>
    <#assign mostrarOtro = valorPerfil == "Otros">
    <#assign valorOtro = (attrs.perfilOtro.value)!''>
    <div class="ifx-field ifx-field--compact" data-perfil-otro <#if !mostrarOtro>hidden</#if>>
        <label for="perfilOtro">${msg("perfilOtro")}*</label>
        <input id="perfilOtro" name="perfilOtro" type="text" value="${valorOtro}"
               maxlength="255" <#if mostrarOtro>required</#if>
               aria-invalid="<#if messagesPerField.existsError('perfilOtro')>true</#if>" />
        <@fieldError name="perfilOtro"/>
    </div>
</#macro>

<#macro camposExtra>
    <#assign conocidos = ["locale", "username", "email", "firstName", "lastName", "departamentoResidencia", "departamentosActuacion", "celular", "instituciones", "perfil", "perfilOtro", "estadoAprobacion"]>
    <#list profile.attributes as a>
        <#if !conocidos?seq_contains(a.name)>
            <@textField name=a.name/>
        </#if>
    </#list>
</#macro>
