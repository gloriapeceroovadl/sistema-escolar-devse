from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.utils import timezone
# IMPORTANTE: Agregamos Sede a las importaciones
from .models import Alumno, Maestro, Grupo, Aviso, Tarea, Entrega, Sede

# 1. Pantalla principal que decide a dónde va cada usuario
@login_required
def home(request):
    user = request.user
    
    try:
        if hasattr(user, 'alumno') and user.alumno is not None:
            return redirect('panel_alumno')
    except:
        pass

    try:
        if hasattr(user, 'maestro') and user.maestro is not None:
            return redirect('panel_maestro')
    except:
        pass

    if user.is_superuser or user.is_staff:
        return redirect('/admin/') 

    return render(request, 'institucional/error.html', {'mensaje': 'Usuario sin rol asignado'})

# 2. Vista exclusiva del Alumno
@login_required
def panel_alumno(request):
    if not hasattr(request.user, 'alumno') or request.user.alumno is None:
        return render(request, 'institucional/error.html', {'mensaje': 'No tienes perfil de alumno asignado.'})
        
    alumno = request.user.alumno
    texto_calif = alumno.calificaciones
    lista_final = []

    try:
        if texto_calif:
            materias = str(texto_calif).split(',')
            for m in materias:
                if m.strip(): 
                    if ':' in m:
                        partes = m.split(':', 1)
                        lista_final.append({'materia': partes[0].strip(), 'nota': partes[1].strip()})
                    else:
                        lista_final.append({'materia': m.strip(), 'nota': '-'})
    except Exception as e:
        pass

    if request.method == 'POST':
        accion = request.POST.get('accion')
        if accion == 'entregar_tarea':
            tarea_id = request.POST.get('tarea_id')
            tarea_obj = Tarea.objects.get(id=tarea_id)
            Entrega.objects.create(tarea=tarea_obj, alumno=alumno)
            return redirect('panel_alumno')

    tareas_del_grupo = Tarea.objects.filter(grupo=alumno.grupo).order_by('fecha_limite')
    entregas_alumno = Entrega.objects.filter(alumno=alumno)
    id_tareas_entregadas = entregas_alumno.values_list('tarea_id', flat=True)

    ahora = timezone.now()
    tareas_pendientes = []
    
    for tarea in tareas_del_grupo:
        if tarea.id not in id_tareas_entregadas:
            estado = "Retrasado" if tarea.fecha_limite < ahora else "Pendiente"
            tareas_pendientes.append({'tarea': tarea, 'estado': estado})

    return render(request, 'institucional/alumno.html', {
        'alumno': alumno,
        'calificaciones_lista': lista_final,
        'tareas_pendientes': tareas_pendientes,
        'entregas': entregas_alumno
    })

# 3. Vista exclusiva del Maestro (AHORA CON GESTIÓN DE GRUPOS)
@login_required
def panel_maestro(request):
    try:
        maestro = request.user.maestro
        grupos = Grupo.objects.filter(maestro_en_cargo=maestro)
        # Cargamos las sedes para que el maestro pueda elegir una al crear un grupo
        sedes = Sede.objects.all() 
        
        if request.method == 'POST':
            accion = request.POST.get('accion')
            
            # 🔥 LÓGICA PARA CREAR GRUPO 🔥
            if accion == 'crear_grupo':
                nombre_grupo = request.POST.get('nombre_grupo')
                sede_id = request.POST.get('sede_id')
                sede_seleccionada = Sede.objects.get(id=sede_id)
                
                Grupo.objects.create(
                    nombre=nombre_grupo,
                    sede=sede_seleccionada,
                    maestro_en_cargo=maestro
                )
                return redirect('panel_maestro')

            # 🔥 LÓGICA PARA ELIMINAR GRUPO 🔥
            elif accion == 'eliminar_grupo':
                grupo_id = request.POST.get('grupo_id')
                # Filtramos por ID y por maestro para que nadie borre grupos ajenos
                grupo_a_borrar = Grupo.objects.get(id=grupo_id, maestro_en_cargo=maestro)
                grupo_a_borrar.delete()
                return redirect('panel_maestro')

            # Lógica para guardar un AVISO
            elif accion == 'crear_aviso':
                titulo = request.POST.get('titulo')
                contenido = request.POST.get('contenido')
                grupo_id = request.POST.get('grupo_id')
                grupo_destino = Grupo.objects.get(id=grupo_id) if grupo_id else None
                    
                Aviso.objects.create(
                    titulo=titulo,
                    contenido=contenido,
                    grupo_destino=grupo_destino,
                    autor=request.user
                )
                return redirect('panel_maestro')
                
            # Lógica para guardar una TAREA
            elif accion == 'crear_tarea':
                titulo = request.POST.get('titulo')
                descripcion = request.POST.get('descripcion')
                fecha_limite = request.POST.get('fecha_limite')
                grupo_id = request.POST.get('grupo_id')
                grupo_seleccionado = Grupo.objects.get(id=grupo_id)
                
                Tarea.objects.create(
                    titulo=titulo,
                    descripcion=descripcion,
                    fecha_limite=fecha_limite,
                    grupo=grupo_seleccionado,
                    maestro=maestro
                )
                return redirect('panel_maestro')
                
            # Lógica para ACTUALIZAR CALIFICACIONES 
            elif accion == 'editar_calificacion':
                alumno_id = request.POST.get('alumno_id')
                nuevas_notas = request.POST.get('calificaciones')
                alumno_editar = Alumno.objects.get(id=alumno_id)
                alumno_editar.calificaciones = nuevas_notas
                alumno_editar.save()
                return redirect('panel_maestro')

        tareas_creadas = Tarea.objects.filter(maestro=maestro).order_by('-fecha_limite')

        return render(request, 'institucional/maestro.html', {
            'grupos': grupos,
            'tareas_creadas': tareas_creadas,
            'maestro': maestro,
            'sedes': sedes  # Pasamos las sedes al HTML
        })
    except Exception as e:
        return redirect('home')

# 4. Muro de Avisos
@login_required
def muro_avisos(request):
    user = request.user
    avisos = []

    try:
        if hasattr(user, 'alumno') and user.alumno:
            avisos = Aviso.objects.filter(grupo_destino__isnull=True) | Aviso.objects.filter(grupo_destino=user.alumno.grupo)
    except:
        pass

    try:
        if hasattr(user, 'maestro') and user.maestro:
            grupos_maestro = Grupo.objects.filter(maestro_en_cargo=user.maestro)
            avisos = Aviso.objects.filter(grupo_destino__isnull=True) | Aviso.objects.filter(grupo_destino__in=grupos_maestro)
    except:
        pass

    avisos = avisos.order_by('-fecha_publicacion')
    return render(request, 'institucional/avisos.html', {'avisos': avisos})