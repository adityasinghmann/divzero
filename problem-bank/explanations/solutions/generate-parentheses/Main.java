import java.io.*;
import java.util.*;

public class Main {
    static void extend(int n, int opened, int closed, String text, List<String> out) {
        //@ full
        if (text.length() == 2 * n) {
            out.add(text);
            return;
        }
        //@ open
        if (opened < n) extend(n, opened + 1, closed, text + "(", out);
        //@ close
        if (closed < opened) extend(n, opened, closed + 1, text + ")", out);
    //@ -
    }

    static List<String> parentheses(int n) {
        //@ start
        List<String> out = new ArrayList<>();
        extend(n, 0, 0, "", out);
        return out;
    //@ -
    }

    public static void main(String[] args) throws IOException {
        //@ io
        BufferedReader in = new BufferedReader(new InputStreamReader(System.in));
        int n = Integer.parseInt(in.readLine().trim());
        System.out.println(String.join("\n", parentheses(n)));
    //@ -
    }
}
