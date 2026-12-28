import java.io.*;
import java.util.*;

public class Main {
    static String alphabet(String[] words) {
        //@ letters
        Map<Character, Set<Character>> after = new TreeMap<>();
        Map<Character, Integer> missing = new TreeMap<>();
        for (String word : words) {
            for (char c : word.toCharArray()) {
                after.put(c, new TreeSet<>());
                missing.put(c, 0);
            }
        }
        //@ compare
        for (int w = 1; w < words.length; w++) {
            String a = words[w - 1], b = words[w];
            int i = 0, shorter = Math.min(a.length(), b.length());
            while (i < shorter && a.charAt(i) == b.charAt(i)) i++;
            if (i == b.length() && a.length() > b.length()) return "INVALID";
            if (i < shorter && after.get(a.charAt(i)).add(b.charAt(i))) {
                missing.merge(b.charAt(i), 1, Integer::sum);
            }
        }
        //@ ready
        PriorityQueue<Character> ready = new PriorityQueue<>();
        for (char letter : missing.keySet()) {
            if (missing.get(letter) == 0) ready.add(letter);
        }
        StringBuilder order = new StringBuilder();
        //@ take
        while (!ready.isEmpty()) {
            char letter = ready.remove();
            order.append(letter);
            //@ open
            for (char later : after.get(letter)) {
                if (missing.merge(later, -1, Integer::sum) == 0) ready.add(later);
            }
        //@ -
        }
        //@ done
        return order.length() == missing.size() ? order.toString() : "INVALID";
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        String[] words = new String[Integer.parseInt(in.readLine().trim())];
        for (int i = 0; i < words.length; i++) words[i] = in.readLine().trim();
        System.out.println(alphabet(words));
    //@ -
    }
}
