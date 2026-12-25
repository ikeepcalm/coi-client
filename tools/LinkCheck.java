import java.io.*;
import java.lang.classfile.*;
import java.lang.classfile.attribute.*;
import java.lang.classfile.constantpool.*;
import java.nio.file.*;
import java.util.*;
import java.util.regex.*;
import java.util.stream.*;
import java.util.zip.*;

/**
 * Checks that a built mod jar links against a given Minecraft + Fabric API pair: every class, method and
 * field it references must exist there, and so must every mixin target, which no compiler checks.
 * Usage: java LinkCheck.java mod.jar minecraft-client.jar fabric-api.jar
 */
public class LinkCheck {
    private static final Pattern SCOPE = Pattern.compile("(net/minecraft|com/mojang/(blaze3d|math)|net/fabricmc/fabric)/.*");
    private static final Pattern MEMBER = Pattern.compile("(?:L([^;]+);)?([^(:]+)(\\([^)]*\\).+)?(?::(.+))?");
    private static final Map<String, ClassModel> WORLD = new HashMap<>();
    private static final Set<String> PROBLEMS = new TreeSet<>();

    public static void main(String[] args) throws IOException {
        Map<String, ClassModel> mod = new TreeMap<>();
        read(Files.readAllBytes(Path.of(args[0])), mod, false);
        for (int i = 1; i < args.length; i++) read(Files.readAllBytes(Path.of(args[i])), WORLD, true);
        for (ClassModel model : mod.values()) check(model);
        PROBLEMS.forEach(System.out::println);
        System.out.println(mod.size() + " classes checked, " + PROBLEMS.size() + " problems");
        if (mod.isEmpty() || !PROBLEMS.isEmpty()) System.exit(1);
    }

    private static void read(byte[] jar, Map<String, ClassModel> into, boolean nested) throws IOException {
        try (ZipInputStream zip = new ZipInputStream(new ByteArrayInputStream(jar))) {
            for (ZipEntry entry; (entry = zip.getNextEntry()) != null; ) {
                if (entry.getName().endsWith(".class")) {
                    ClassModel model = ClassFile.of().parse(zip.readAllBytes());
                    into.put(model.thisClass().asInternalName(), model);
                } else if (nested && entry.getName().endsWith(".jar")) read(zip.readAllBytes(), into, true);
            }
        }
    }

    private static void check(ClassModel model) {
        String in = model.thisClass().asInternalName();
        for (PoolEntry entry : model.constantPool()) {
            if (entry instanceof ClassEntry type) {
                String name = type.asInternalName().replaceAll("^\\[+L?|;$", "");
                if (SCOPE.matcher(name).matches() && !WORLD.containsKey(name)) problem(in, "class " + name);
            } else if (entry instanceof MemberRefEntry ref && SCOPE.matcher(ref.owner().asInternalName()).matches()
                    && WORLD.containsKey(ref.owner().asInternalName())
                    && !has(ref.owner().asInternalName(), ref.name().stringValue(), ref.type().stringValue(), true)) {
                problem(in, ref.owner().asInternalName() + "." + ref.name().stringValue() + " " + ref.type().stringValue());
            }
        }
        List<String> targets = annotations(model).filter(a -> named(a, "Mixin")).flatMap(LinkCheck::strings)
                .map(s -> s.replace('.', '/').replaceAll("^L|;$", "")).toList();
        if (targets.isEmpty()) return;
        for (String target : targets) {
            if (!WORLD.containsKey(target)) problem(in, "mixin target " + target);
            else Stream.concat(model.methods().stream(), model.fields().stream())
                    .forEach(member -> checkMixinMember(in, target, member));
        }
    }

    private static void checkMixinMember(String in, String target, AttributedElement member) {
        String name = member instanceof MethodModel m ? m.methodName().stringValue() : ((FieldModel) member).fieldName().stringValue();
        String type = member instanceof MethodModel m ? m.methodType().stringValue() : ((FieldModel) member).fieldType().stringValue();
        annotations(member).forEach(annotation -> {
            if (named(annotation, "Shadow") && !has(target, name, type, false)) problem(in, "@Shadow " + target + "." + name + " " + type);
            boolean accessor = named(annotation, "Accessor") || named(annotation, "Invoker");
            for (AnnotationElement element : annotation.elements()) {
                String key = element.name().stringValue();
                if (key.equals("method") || accessor && key.equals("value")) {
                    strings(element.value()).forEach(s -> member(in, target, s, target));
                } else if (key.equals("at")) nested(element.value()).forEach(at -> at.elements().stream()
                        .filter(e -> e.name().stringValue().equals("target")).flatMap(e -> strings(e.value()))
                        .forEach(s -> { member(in, null, s, target); called(in, target, annotation, s); }));
            }
        });
    }

    private static void member(String in, String owner, String spec, String mixinTarget) {
        Matcher m = MEMBER.matcher(spec);
        if (!m.matches()) { problem(in, "unreadable target " + spec); return; }
        String type = m.group(3) != null ? m.group(3) : m.group(4);
        String where = m.group(1) != null ? m.group(1) : owner;
        if (where != null && SCOPE.matcher(where).matches() && !has(where, m.group(2), type, owner == null))
            problem(in, "injection into " + mixinTarget + ": no " + where + "." + m.group(2) + " " + type);
    }

    /** The instruction an @At names must still be inside the method it is looked for in. */
    private static void called(String in, String target, AnnotationInfo info, String spec) {
        Matcher wanted = MEMBER.matcher(spec);
        if (!wanted.matches() || wanted.group(1) == null) return;
        info.elements().stream().filter(e -> e.name().stringValue().equals("method")).flatMap(e -> strings(e.value())).forEach(method -> {
            String bare = method.replaceAll("\\(.*", "");
            boolean found = WORLD.get(target).methods().stream().filter(m -> bare.endsWith("*")
                            ? m.methodName().stringValue().startsWith(bare.substring(0, bare.length() - 1)) : m.methodName().stringValue().equals(bare))
                    .flatMap(m -> m.code().stream()).flatMap(c -> c.elementList().stream()).anyMatch(e ->
                            e instanceof java.lang.classfile.instruction.InvokeInstruction i && i.name().stringValue().equals(wanted.group(2))
                                    && i.owner().asInternalName().equals(wanted.group(1))
                            || e instanceof java.lang.classfile.instruction.FieldInstruction f && f.name().stringValue().equals(wanted.group(2)));
            if (!found) problem(in, target + "." + bare + " no longer calls " + spec);
        });
    }

    private static boolean has(String owner, String name, String type, boolean inherited) {
        ClassModel model = WORLD.get(owner);
        if (model == null) return !SCOPE.matcher(owner).matches() && !owner.equals("java/lang/Object") || objectMethod(name);
        if (Stream.concat(model.methods().stream().map(m -> m.methodName().stringValue() + " " + m.methodType().stringValue()),
                model.fields().stream().map(f -> f.fieldName().stringValue() + " " + f.fieldType().stringValue()))
                .anyMatch(s -> name.endsWith("*") ? s.startsWith(name.substring(0, name.length() - 1))
                        : type == null ? s.startsWith(name + " ") : s.equals(name + " " + type))) return true;
        if (!inherited) return false;
        return Stream.concat(model.superclass().stream(), model.interfaces().stream())
                .anyMatch(parent -> has(parent.asInternalName(), name, type, true)) || objectMethod(name);
    }

    private static boolean objectMethod(String name) {
        return Arrays.stream(Object.class.getDeclaredMethods()).anyMatch(m -> m.getName().equals(name));
    }

    private record AnnotationInfo(String type, List<AnnotationElement> elements) {}

    private static Stream<AnnotationInfo> annotations(AttributedElement element) {
        return Stream.concat(element.findAttribute(Attributes.runtimeVisibleAnnotations()).stream().flatMap(a -> a.annotations().stream()),
                element.findAttribute(Attributes.runtimeInvisibleAnnotations()).stream().flatMap(a -> a.annotations().stream()))
                .map(a -> new AnnotationInfo(a.className().stringValue(), a.elements()));
    }

    private static boolean named(AnnotationInfo info, String simple) { return info.type().endsWith("/" + simple + ";"); }

    private static Stream<String> strings(AnnotationInfo info) { return info.elements().stream().flatMap(e -> strings(e.value())); }

    private static Stream<String> strings(AnnotationValue value) {
        return switch (value) {
            case AnnotationValue.OfString s -> Stream.of(s.stringValue());
            case AnnotationValue.OfClass c -> Stream.of(c.className().stringValue());
            case AnnotationValue.OfArray a -> a.values().stream().flatMap(LinkCheck::strings);
            default -> Stream.empty();
        };
    }

    private static Stream<AnnotationInfo> nested(AnnotationValue value) {
        return switch (value) {
            case AnnotationValue.OfAnnotation a -> Stream.of(new AnnotationInfo(a.annotation().className().stringValue(), a.annotation().elements()));
            case AnnotationValue.OfArray a -> a.values().stream().flatMap(LinkCheck::nested);
            default -> Stream.empty();
        };
    }

    private static void problem(String in, String what) { PROBLEMS.add(in + ": " + what); }
}
